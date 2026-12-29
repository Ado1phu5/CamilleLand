// Camille Island Frida Agent
// 基于原版 script.js 改造：非阻塞持久监听、模块软开关、200ms 合并防刷屏、参数过滤修复

// ==================== 全局状态 ====================
var MODULE_NAMES = [
    'permission', 'phone', 'system', 'app', 'location', 'network',
    'camera', 'bluetooth', 'file', 'media', 'sensor', 'custom'
];

var g_enabledModules = {};
for (var _mi = 0; _mi < MODULE_NAMES.length; _mi++) {
    g_enabledModules[MODULE_NAMES[_mi]] = true;
}

var g_pkgName = '';
var g_initialized = false;
var g_currentModule = '';
var g_hookDepth = 0;
var g_customRules = [];
var g_installedCustomKeys = {};
var g_pendingAlerts = {};
var g_bypassInstalled = false;

// Frida 16 / 17 兼容辅助：Frida 17 移除了静态 Module.findExportByName 与 Memory.read/writeUtf8String
function findExportCompat(moduleName, exportName) {
    try {
        if (typeof Process !== 'undefined' && Process.getModuleByName) {
            var m = Process.getModuleByName(moduleName);
            if (m && m.findExportByName) return m.findExportByName(exportName);
        }
    } catch (e) {}
    try {
        if (typeof Module !== 'undefined' && Module.findExportByName) {
            return Module.findExportByName(moduleName, exportName);
        }
    } catch (e) {}
    return null;
}

function ptrReadUtf8(ptrVal) {
    try {
        if (ptrVal && typeof ptrVal.readUtf8String === 'function') return ptrVal.readUtf8String();
    } catch (e) {}
    try { return Memory.readUtf8String(ptrVal); } catch (e) {}
    return null;
}

function ptrWriteUtf8(ptrVal, text) {
    try {
        if (ptrVal && typeof ptrVal.writeUtf8String === 'function') { ptrVal.writeUtf8String(text); return; }
    } catch (e) {}
    try { Memory.writeUtf8String(ptrVal, text); } catch (e) {}
}

// 绕过TracerPid检测（默认关闭，由 init 的 bypass_tracerpid 开关控制）
var ByPassTracerPid = function () {
    var fgetsPtr = findExportCompat('libc.so', 'fgets');
    if (!fgetsPtr) {
        console.log('[camille] fgets not found, skip ByPassTracerPid');
        return;
    }
    var fgets = new NativeFunction(fgetsPtr, 'pointer', ['pointer', 'int', 'pointer']);
    Interceptor.replace(fgetsPtr, new NativeCallback(function (buffer, size, fp) {
        var retval = fgets(buffer, size, fp);
        var bufstr = ptrReadUtf8(buffer);
        if (bufstr && bufstr.indexOf('TracerPid:') > -1) {
            ptrWriteUtf8(buffer, 'TracerPid:\t0');
        }
        return retval;
    }, 'pointer', ['pointer', 'int', 'pointer']));
};

// 获取调用链
function getStackTrace() {
    var result = '';
    try {
        var Exception = Java.use('java.lang.Exception');
        var ins = Exception.$new('Exception');
        var straces = ins.getStackTrace();
        if (straces !== undefined && straces !== null) {
            for (var i = 0; i < straces.length; i++) {
                result += '   ' + straces[i].toString() + '\r\n';
            }
        }
        ins.$dispose();
    } catch (e) {
        result = '';
    }
    return result;
}

function pad2(n) {
    return n < 10 ? '0' + n : '' + n;
}

function get_format_time() {
    var myDate = new Date();
    return myDate.getFullYear() + '-' + pad2(myDate.getMonth() + 1) + '-' + pad2(myDate.getDate()) +
        ' ' + pad2(myDate.getHours()) + ':' + pad2(myDate.getMinutes()) + ':' + pad2(myDate.getSeconds());
}

// 安全字符串化参数，兼容 undefined / 循环引用 / Java 对象
function safeStringifyValue(val) {
    if (val === undefined) return 'undefined';
    if (val === null) return 'null';
    try {
        var s = JSON.stringify(val);
        if (typeof s === 'string') return s;
    } catch (e) {}
    try {
        return String(val);
    } catch (e2) {
        return '[unprintable]';
    }
}

function buildArgsString(args) {
    if (!args || args.length === 0) return '无参数';
    var parts = [];
    for (var j = 0; j < args.length; j++) {
        parts.push('参数' + j + '：' + safeStringifyValue(args[j]));
    }
    return parts.join('\r\n');
}

// 参数过滤：传了非空 targetArgs 时，要求每个过滤值都能在 arguments 中找到（字符串宽松比较）
function matchTargetArgs(targetArgs, args) {
    if (!Array.isArray(targetArgs) || targetArgs.length === 0) return true;
    var argumentValues = [];
    for (var i = 0; i < args.length; i++) {
        argumentValues.push(args[i]);
    }
    for (var t = 0; t < targetArgs.length; t++) {
        var filterVal = targetArgs[t];
        var found = false;
        for (var k = 0; k < argumentValues.length; k++) {
            var argStr;
            try { argStr = String(argumentValues[k]); } catch (e) { argStr = ''; }
            var filterStr;
            try { filterStr = String(filterVal); } catch (e2) { filterStr = ''; }
            if (argStr === filterStr) {
                found = true;
                break;
            }
        }
        if (!found) return false;
    }
    return true;
}

function safeSend(obj) {
    try {
        send(obj);
    } catch (e) {
        console.log('[camille] send err: ' + e);
    }
}

// R5 权限授予状态实时快照（1.5s 本地缓存，避免高频事件重复 binder 查询）
var g_permStateCache = {};
function getModulePermState(moduleName) {
    var permMap = {
        'location': ['android.permission.ACCESS_FINE_LOCATION', 'android.permission.ACCESS_COARSE_LOCATION'],
        'phone': ['android.permission.READ_PHONE_STATE'],
        'camera': ['android.permission.CAMERA'],
        'media': ['android.permission.RECORD_AUDIO']
    };
    var perms = permMap[moduleName];
    if (!perms) return 'unknown';
    var nowMs = (new Date()).getTime();
    var cached = g_permStateCache[moduleName];
    if (cached && (nowMs - cached.ts) < 1500) {
        return cached.state;
    }
    var state = 'unknown';
    try {
        Java.perform(function () {
            var AT = Java.use('android.app.ActivityThread');
            var ctx = AT.currentApplication();
            if (!ctx) return;
            var pm = ctx.getPackageManager();
            var anyGranted = false;
            for (var i = 0; i < perms.length; i++) {
                if (pm.checkPermission(perms[i], ctx.getPackageName()) === 0) {
                    anyGranted = true;
                    break;
                }
            }
            state = anyGranted ? 'granted' : 'denied';
        });
    } catch (e) {
        state = 'unknown';
    }
    g_permStateCache[moduleName] = { state: state, ts: nowMs };
    return state;
}

// 告警发送：200ms 合并窗口（首条立即 send(count=1)，窗口内累加，到期若有累积再发一条 count=N）
function alertSend(moduleName, action, messages, arg, mergeSuffix) {
    try {
        if (!g_enabledModules[moduleName]) return;
    } catch (e) {
        return;
    }
    // 轻量指纹 key（不预先序列化参数）：合并窗口内命中只做计数，避免重复 JSON.stringify 与抓堆栈拖卡主线程
    var key = String(moduleName) + '|' + String(action) + (mergeSuffix ? ('|' + mergeSuffix) : '');
    var entry = g_pendingAlerts[key];
    if (!entry) {
        var stacks = '';
        var msgVal = messages;
        var argVal = arg;
        try { msgVal = (typeof messages === 'function') ? messages() : messages; } catch (e) { msgVal = String(messages); }
        try { argVal = (typeof arg === 'function') ? arg() : arg; } catch (e) { argVal = '无参数'; }
        try { stacks = getStackTrace(); } catch (e) { stacks = ''; }
        if (typeof stacks !== 'string') stacks = '';
        if (typeof msgVal !== 'string') msgVal = String(msgVal || '');
        if (typeof argVal !== 'string') argVal = String(argVal || '无参数');
        var permState = getModulePermState(moduleName);
        var payload = {
            module: moduleName,
            action: action,
            messages: msgVal,
            arg: argVal,
            stacks: stacks,
            perm_state: permState
        };
        safeSend({
            'type': 'notice',
            'module': payload.module,
            'time': get_format_time(),
            'ts_ms': (new Date()).getTime(),
            'action': payload.action,
            'messages': payload.messages,
            'arg': payload.arg,
            'stacks': payload.stacks,
            'perm_state': payload.perm_state,
            'count': 1
        });
        entry = {
            'count': 0,
            'payload': payload,
            'timer': setTimeout(function () {
                var cur = g_pendingAlerts[key];
                delete g_pendingAlerts[key];
                if (cur && cur.count > 0) {
                    safeSend({
                        'type': 'notice',
                        'module': cur.payload.module,
                        'time': get_format_time(),
                        'ts_ms': (new Date()).getTime(),
                        'action': cur.payload.action,
                        'messages': cur.payload.messages,
                        'arg': cur.payload.arg,
                        'stacks': cur.payload.stacks,
                        'perm_state': cur.payload.perm_state || 'unknown',
                        'count': cur.count
                    });
                }
            }, 200)
        };
        g_pendingAlerts[key] = entry;
    } else {
        entry.count++;
    }
}

// 增强健壮性，避免有的设备无法使用 Array.isArray 方法
if (!Array.isArray) {
    Array.isArray = function (arg) {
        return Object.prototype.toString.call(arg) === '[object Array]';
    };
}

// hook 方法（moduleName 显式指定或通过 g_currentModule 归属）
// 原方法抛出异常（如权限拒绝抛 SecurityException）时也上报一次调用尝试，并原样重抛异常：
// 部分 ROM 权限拒绝时接口直接抛异常，若只在正常返回后上报会完全漏掉「拒绝权限后仍调用敏感接口」行为。
function reportHookException(modName, action, messages, argsRef, err) {
    try {
        var errStr = '';
        try { errStr = String(err); } catch (_) { errStr = ''; }
        // 仅上报权限/安全策略拒绝类异常（SecurityException），避免 App 常规参数错误(IllegalArgumentException 等)产生噪音
        if (errStr.indexOf('SecurityException') === -1) return;
        if (errStr.length > 100) errStr = errStr.slice(0, 100);
        alertSend(modName, action, String(messages) + '（权限拒绝抛出异常被拦截：' + errStr + '）', function () { return buildArgsString(argsRef); }, 'EX');
    } catch (_) {}
}

function hookMethod(targetClass, targetMethod, targetArgs, action, messages, moduleName) {
    var _Class;
    try {
        _Class = Java.use(targetClass);
    } catch (e) {
        return false;
    }
    var modName = moduleName || g_currentModule || '';
    var mMethod = targetMethod;
    var mArgs = targetArgs;
    var mAction = action;
    var mMessages = messages;

    if (mMethod === '<init>') mMethod = '$init';

    if (mMethod == '$init') {
        try {
            var overloadCount = _Class.$init.overloads.length;
            for (var i = 0; i < overloadCount; i++) {
                _Class.$init.overloads[i].implementation = function () {
                    if (!g_enabledModules[modName] || g_hookDepth > 0) {
                        return this.$init.apply(this, arguments);
                    }
                    if (!matchTargetArgs(mArgs, arguments)) {
                        return this.$init.apply(this, arguments);
                    }
                    g_hookDepth++;
                    try {
                        var temp = this.$init.apply(this, arguments);
                        var _argRef = arguments;
                        alertSend(modName, mAction, mMessages, function () { return buildArgsString(_argRef); });
                        return temp;
                    } finally {
                        g_hookDepth--;
                    }
                };
            }
        } catch (e) {
            console.log('[camille] hook $init err: ' + e);
            return false;
        }
    } else {
        try {
            var overloadCount = _Class[mMethod].overloads.length;
            for (var i = 0; i < overloadCount; i++) {
                _Class[mMethod].overloads[i].implementation = function () {
                    if (!g_enabledModules[modName] || g_hookDepth > 0) {
                        return this[mMethod].apply(this, arguments);
                    }
                    if (!matchTargetArgs(mArgs, arguments)) {
                        return this[mMethod].apply(this, arguments);
                    }
                    g_hookDepth++;
                    try {
                        var temp = this[mMethod].apply(this, arguments);
                        var _argRef = arguments;
                        alertSend(modName, mAction, mMessages, function () { return buildArgsString(_argRef); });
                        return temp;
                    } catch (err) {
                        reportHookException(modName, mAction, mMessages, arguments, err);
                        throw err;
                    } finally {
                        g_hookDepth--;
                    }
                };
            }
        } catch (e) {
            console.log('[camille] hook(' + mMethod + ') 方法失败，请检查该方法是否存在: ' + e);
            return false;
        }
    }
    return true;
}

// hook 类中一组方法（去掉不存在的方法，兼容各 Android 版本）
function hook(targetClass, methodData, moduleName) {
    var modName = moduleName || g_currentModule || '';
    var _Class;
    try {
        _Class = Java.use(targetClass);
    } catch (e) {
        return false;
    }
    var methods = [];
    try {
        methods = _Class.class.getDeclaredMethods();
    } catch (e) {
        methods = [];
    }

    methodData.forEach(function (md) {
        if (!md || !md.methodName) return;
        if (md.methodName == '$init') {
            hookMethod(targetClass, md.methodName, md.args, md.action, md.messages, modName);
            return;
        }
        for (var i = 0; i < methods.length; i++) {
            var mStr = '';
            try { mStr = methods[i].toString(); } catch (e) { continue; }
            if (mStr.indexOf('.' + md.methodName + '(') != -1) {
                hookMethod(targetClass, md.methodName, md.args, md.action, md.messages, modName);
                break;
            }
        }
    });
    return true;
}

// hook 获取其他 app 信息 api，在 JS 本地用 g_pkgName 排除应用自身（严禁同步阻塞）
function hookApplicationPackageManagerExceptSelf(targetMethod, action, moduleName) {
    var modName = moduleName || g_currentModule || 'app';
    var mMethod = targetMethod;
    var mAction = action;
    var _ApplicationPackageManager;
    try {
        _ApplicationPackageManager = Java.use('android.app.ApplicationPackageManager');
        var overloadCount = _ApplicationPackageManager[mMethod].overloads.length;
        for (var i = 0; i < overloadCount; i++) {
            _ApplicationPackageManager[mMethod].overloads[i].implementation = function () {
                if (!g_enabledModules[modName] || g_hookDepth > 0) {
                    return this[mMethod].apply(this, arguments);
                }
                g_hookDepth++;
                try {
                    var temp = this[mMethod].apply(this, arguments);
                    if (arguments.length > 0 && g_pkgName && String(arguments[0]) === String(g_pkgName)) {
                        return temp;
                    }
                    var _argRef = arguments;
                    var _resRef = temp;
                    alertSend(modName, mAction, function () { return mMethod + '获取的数据为：' + safeStringifyValue(_resRef); }, function () { return buildArgsString(_argRef); });
                    return temp;
                } catch (err) {
                    reportHookException(modName, mAction, mAction, arguments, err);
                    throw err;
                } finally {
                    g_hookDepth--;
                }
            };
        }
    } catch (e) {
        console.log('[camille] hookApplicationPackageManagerExceptSelf err: ' + e);
        return false;
    }
    return true;
}

// ==================== 12 个模块定义（保持原版全部覆盖面） ====================

// 申请权限 -> permission
function checkRequestPermission() {
    var mod = 'permission';
    var action = '申请权限';

    //老项目
    hook('android.support.v4.app.ActivityCompat', [
        {'methodName': 'requestPermissions', 'action': action, 'messages': '申请具体权限看"参数1"'}
    ], mod);

    hook('androidx.core.app.ActivityCompat', [
        {'methodName': 'requestPermissions', 'action': action, 'messages': '申请具体权限看"参数1"'}
    ], mod);

    // 原生框架直调（未使用 AndroidX 的 App，ActivityCompat 内部委托也会被 g_hookDepth 防重入去重）
    hook('android.app.Activity', [
        {'methodName': 'requestPermissions', 'action': action, 'messages': '申请具体权限看"参数1"'}
    ], mod);
}

// 获取电话相关信息 -> phone
function getPhoneState() {
    var mod = 'phone';
    var action = '获取电话相关信息';

    hook('android.telephony.TelephonyManager', [
        // Android 8.0
        {'methodName': 'getDeviceId', 'action': action, 'messages': '获取IMEI'},
        // Android 8.1、9   android 10获取不到
        {'methodName': 'getImei', 'action': action, 'messages': '获取IMEI'},

        {'methodName': 'getMeid', 'action': action, 'messages': '获取MEID'},
        {'methodName': 'getLine1Number', 'action': action, 'messages': '获取电话号码标识符'},
        {'methodName': 'getSimSerialNumber', 'action': action, 'messages': '获取IMSI/iccid'},
        {'methodName': 'getSubscriberId', 'action': action, 'messages': '获取IMSI'},
        {'methodName': 'getSimOperator', 'action': action, 'messages': '获取MCC/MNC'},
        {'methodName': 'getNetworkOperator', 'action': action, 'messages': '获取MCC/MNC'},
        {'methodName': 'getSimCountryIso', 'action': action, 'messages': '获取SIM卡国家代码'},

        {'methodName': 'getCellLocation', 'action': action, 'messages': '获取电话当前位置信息'},
        {'methodName': 'getAllCellInfo', 'action': action, 'messages': '获取电话当前位置信息'},
        {'methodName': 'requestCellInfoUpdate', 'action': action, 'messages': '获取基站信息'},
        {'methodName': 'getServiceState', 'action': action, 'messages': '获取sim卡是否可用'}
    ], mod);

    // 电信卡cid lac
    hook('android.telephony.cdma.CdmaCellLocation', [
        {'methodName': 'getBaseStationId', 'action': action, 'messages': '获取基站cid信息'},
        {'methodName': 'getNetworkId', 'action': action, 'messages': '获取基站lac信息'}
    ], mod);

    // 移动联通卡 cid/lac
    hook('android.telephony.gsm.GsmCellLocation', [
        {'methodName': 'getCid', 'action': action, 'messages': '获取基站cid信息'},
        {'methodName': 'getLac', 'action': action, 'messages': '获取基站lac信息'}
    ], mod);

    // 短信
    hook('android.telephony.SmsManager', [
        {'methodName': 'sendTextMessageInternal', 'action': action, 'messages': '获取短信信息-发送短信'},
        {'methodName': 'getDefault', 'action': action, 'messages': '获取短信信息-发送短信'},
        {'methodName': 'sendTextMessageWithSelfPermissions', 'action': action, 'messages': '获取短信信息-发送短信'},
        {'methodName': 'sendMultipartTextMessageInternal', 'action': action, 'messages': '获取短信信息-发送短信'},
        {'methodName': 'sendDataMessage', 'action': action, 'messages': '获取短信信息-发送短信'},
        {'methodName': 'sendDataMessageWithSelfPermissions', 'action': action, 'messages': '获取短信信息-发送短信'}
    ], mod);
}

// 系统信息(AndroidId/标识/content敏感信息) -> system
function getSystemData() {
    var mod = 'system';
    var action = '获取系统信息';

    hook('android.provider.Settings$Secure', [
        {'methodName': 'getString', 'args': ['android_id'], 'action': action, 'messages': '获取安卓ID'}
    ], mod);
    hook('android.provider.Settings$System', [
        {'methodName': 'getString', 'args': ['android_id'], 'action': action, 'messages': '获取安卓ID'}
    ], mod);

    hook('android.os.Build', [
        {'methodName': 'getSerial', 'action': action, 'messages': '获取设备序列号'}
    ], mod);

    hook('android.app.admin.DevicePolicyManager', [
        {'methodName': 'getWifiMacAddress', 'action': action, 'messages': '获取mac地址'}
    ], mod);

    hook('android.content.ClipboardManager', [
        {'methodName': 'getPrimaryClip', 'action': action, 'messages': '读取剪切板信息'},
        {'methodName': 'setPrimaryClip', 'action': action, 'messages': '写入剪切板信息'}
    ], mod);

    hook('android.telephony.UiccCardInfo', [
        {'methodName': 'getIccId', 'action': action, 'messages': '读取手机IccId信息'}
    ], mod);

    //小米
    hook('com.android.id.impl.IdProviderImpl', [
        {'methodName': 'getUDID', 'action': action, 'messages': '读取小米手机UDID'},
        {'methodName': 'getOAID', 'action': action, 'messages': '读取小米手机OAID'},
        {'methodName': 'getVAID', 'action': action, 'messages': '读取小米手机VAID'},
        {'methodName': 'getAAID', 'action': action, 'messages': '读取小米手机AAID'}
    ], mod);

    //三星
    hook('com.samsung.android.deviceidservice.IDeviceIdService$Stub$Proxy', [
        {'methodName': 'getOAID', 'action': action, 'messages': '读取三星手机OAID'},
        {'methodName': 'getVAID', 'action': action, 'messages': '读取三星手机VAID'},
        {'methodName': 'getAAID', 'action': action, 'messages': '读取三星手机AAID'}
    ], mod);

    hook('repeackage.com.samsung.android.deviceidservice.IDeviceIdService$Stub$Proxy', [
        {'methodName': 'getOAID', 'action': action, 'messages': '读取三星手机OAID'},
        {'methodName': 'getVAID', 'action': action, 'messages': '读取三星手机VAID'},
        {'methodName': 'getAAID', 'action': action, 'messages': '读取三星手机AAID'}
    ], mod);

    //获取content敏感信息
    var contact_authority = '';
    var calendar_authority = '';
    var browser_authority = '';
    var media_authority = '';
    try {
        // 通讯录内容
        var ContactsContract = Java.use('android.provider.ContactsContract');
        contact_authority = String(ContactsContract.class.getDeclaredField('AUTHORITY').get('java.lang.Object'));
    } catch (e) {
        console.log(e);
    }
    try {
        // 日历内容
        var CalendarContract = Java.use('android.provider.CalendarContract');
        calendar_authority = String(CalendarContract.class.getDeclaredField('AUTHORITY').get('java.lang.Object'));
    } catch (e) {
        console.log(e);
    }
    try {
        // 浏览器内容
        var BrowserContract = Java.use('android.provider.BrowserContract');
        browser_authority = String(BrowserContract.class.getDeclaredField('AUTHORITY').get('java.lang.Object'));
    } catch (e) {
        console.log(e);
    }
    try {
        // 相册内容
        var MediaStore = Java.use('android.provider.MediaStore');
        media_authority = String(MediaStore.class.getDeclaredField('AUTHORITY').get('java.lang.Object'));
    } catch (e) {
        console.log(e);
    }
    try {
        var ContentResolver = Java.use('android.content.ContentResolver');
        var queryLength = ContentResolver.query.overloads.length;
        for (var i = 0; i < queryLength; i++) {
            ContentResolver.query.overloads[i].implementation = function () {
                if (!g_enabledModules[mod] || g_hookDepth > 0) {
                    return this.query.apply(this, arguments);
                }
                g_hookDepth++;
                try {
                    var temp = this.query.apply(this, arguments);
                    var uriStr = '';
                    try { uriStr = arguments[0] ? String(arguments[0]) : ''; } catch (e) { uriStr = ''; }
                    var _argRef = arguments;
                    var _lazyArg = function () { return buildArgsString(_argRef); };
                    if (contact_authority && uriStr.indexOf(contact_authority) != -1) {
                        alertSend(mod, action, '获取手机通信录内容', _lazyArg);
                    } else if (calendar_authority && uriStr.indexOf(calendar_authority) != -1) {
                        alertSend(mod, action, '获取日历内容', _lazyArg);
                    } else if (browser_authority && uriStr.indexOf(browser_authority) != -1) {
                        alertSend(mod, action, '获取浏览器内容', _lazyArg);
                    } else if (media_authority && uriStr.indexOf(media_authority) != -1) {
                        alertSend(mod, action, '获取相册内容', _lazyArg);
                    }
                    return temp;
                } catch (err) {
                    try {
                        var _uriEx = arguments[0] ? String(arguments[0]) : '';
                        if ((contact_authority && _uriEx.indexOf(contact_authority) != -1) ||
                            (calendar_authority && _uriEx.indexOf(calendar_authority) != -1) ||
                            (browser_authority && _uriEx.indexOf(browser_authority) != -1) ||
                            (media_authority && _uriEx.indexOf(media_authority) != -1)) {
                            reportHookException(mod, action, 'ContentResolver.query 敏感URI查询', arguments, err);
                        }
                    } catch (_) {}
                    throw err;
                } finally {
                    g_hookDepth--;
                }
            };
        }
    } catch (e) {
        console.log(e);
    }
}

// 获取其他app信息 -> app
function getPackageManager() {
    var mod = 'app';
    var action = '获取其他app信息';

    hook('android.content.pm.PackageManager', [
        {'methodName': 'getInstalledPackages', 'action': action, 'messages': 'APP获取了其他app信息'},
        {'methodName': 'getInstalledApplications', 'action': action, 'messages': 'APP获取了其他app信息'}
    ], mod);

    hook('android.app.ApplicationPackageManager', [
        {'methodName': 'getInstalledPackages', 'action': action, 'messages': 'APP获取了其他app信息'},
        {'methodName': 'getInstalledApplications', 'action': action, 'messages': 'APP获取了其他app信息'},
        {'methodName': 'queryIntentActivities', 'action': action, 'messages': 'APP获取了其他app信息'}
    ], mod);

    hook('android.app.ActivityManager', [
        {'methodName': 'getRunningAppProcesses', 'action': action, 'messages': '获取了正在运行的App'},
        {'methodName': 'getRunningServiceControlPanel', 'action': action, 'messages': '获取了正在运行的服务面板'}
    ], mod);

    //需排除应用本身（JS 本地判断 g_pkgName，无同步阻塞）
    hookApplicationPackageManagerExceptSelf('getApplicationInfo', action, mod);
    hookApplicationPackageManagerExceptSelf('getPackageInfoAsUser', action, mod);
    hookApplicationPackageManagerExceptSelf('getInstallerPackageName', action, mod);
}

// 获取位置信息 -> location
function getGSP() {
    var mod = 'location';
    var action = '获取位置信息';

    hook('android.location.LocationManager', [
        {'methodName': 'requestLocationUpdates', 'action': action, 'messages': action},
        {'methodName': 'getLastKnownLocation', 'action': action, 'messages': action},
        {'methodName': 'getBestProvider', 'action': action, 'messages': action},
        {'methodName': 'getGnssHardwareModelName', 'action': action, 'messages': action},
        {'methodName': 'getGnssYearOfHardware', 'action': action, 'messages': action},
        {'methodName': 'getProvider', 'action': action, 'messages': action},
        {'methodName': 'requestSingleUpdate', 'action': action, 'messages': action},
        {'methodName': 'getCurrentLocation', 'action': action, 'messages': action}
    ], mod);

    hook('android.location.Location', [
        {'methodName': 'getAccuracy', 'action': action, 'messages': action},
        {'methodName': 'getAltitude', 'action': action, 'messages': action},
        {'methodName': 'getBearing', 'action': action, 'messages': action},
        {'methodName': 'getBearingAccuracyDegrees', 'action': action, 'messages': action},
        {'methodName': 'getElapsedRealtimeNanos', 'action': action, 'messages': action},
        {'methodName': 'getExtras', 'action': action, 'messages': action},
        {'methodName': 'getLatitude', 'action': action, 'messages': action},
        {'methodName': 'getLongitude', 'action': action, 'messages': action},
        {'methodName': 'getProvider', 'action': action, 'messages': action},
        {'methodName': 'getSpeed', 'action': action, 'messages': action},
        {'methodName': 'getSpeedAccuracyMetersPerSecond', 'action': action, 'messages': action},
        {'methodName': 'getTime', 'action': action, 'messages': action},
        {'methodName': 'getVerticalAccuracyMeters', 'action': action, 'messages': action}
    ], mod);

    hook('android.location.Geocoder', [
        {'methodName': 'getFromLocation', 'action': action, 'messages': action},
        {'methodName': 'getFromLocationName', 'action': action, 'messages': action}
    ], mod);
}

// 调用摄像头(hook，防止静默拍照) -> camera
function getCamera() {
    var mod = 'camera';
    var action = '调用摄像头';

    hook('android.hardware.Camera', [
        {'methodName': 'open', 'action': action, 'messages': action}
    ], mod);

    hook('android.hardware.camera2.CameraManager', [
        {'methodName': 'openCamera', 'action': action, 'messages': action}
    ], mod);

    hook('androidx.camera.core.ImageCapture', [
        {'methodName': 'takePicture', 'action': action, 'messages': '调用摄像头拍照'}
    ], mod);
}

// 获取网络信息 -> network
function getNetwork() {
    var mod = 'network';
    var action = '获取网络信息';

    hook('android.net.wifi.WifiInfo', [
        {'methodName': 'getMacAddress', 'action': action, 'messages': '获取Mac地址'},
        {'methodName': 'getSSID', 'action': action, 'messages': '获取wifi SSID'},
        {'methodName': 'getBSSID', 'action': action, 'messages': '获取wifi BSSID'}
    ], mod);

    hook('android.net.wifi.WifiManager', [
        {'methodName': 'getConnectionInfo', 'action': action, 'messages': '获取wifi信息'},
        {'methodName': 'getConfiguredNetworks', 'action': action, 'messages': '获取wifi信息'},
        {'methodName': 'getScanResults', 'action': action, 'messages': '获取wifi信息'},
        {'methodName': 'getWifiState', 'action': action, 'messages': '获取wifi状态信息'}
    ], mod);

    hook('java.net.InetAddress', [
        {'methodName': 'getHostAddress', 'action': action, 'messages': '获取IP地址'},
        {'methodName': 'getAddress', 'action': action, 'messages': '获取网络address信息'},
        {'methodName': 'getHostName', 'action': action, 'messages': '获取网络hostname信息'}
    ], mod);

    hook('java.net.Inet4Address', [
        {'methodName': 'getHostAddress', 'action': action, 'messages': '获取IP地址'}
    ], mod);

    hook('java.net.Inet6Address', [
        {'methodName': 'getHostAddress', 'action': action, 'messages': '获取IP地址'}
    ], mod);

    hook('java.net.NetworkInterface', [
        {'methodName': 'getHardwareAddress', 'action': action, 'messages': '获取Mac地址'}
    ], mod);

    hook('android.net.NetworkInfo', [
        {'methodName': 'getType', 'action': action, 'messages': '获取网络类型'},
        {'methodName': 'getTypeName', 'action': action, 'messages': '获取网络类型名称'},
        {'methodName': 'getExtraInfo', 'action': action, 'messages': '获取网络名称'},
        {'methodName': 'isAvailable', 'action': action, 'messages': '获取网络是否可用'},
        {'methodName': 'isConnected', 'action': action, 'messages': '获取网络是否连接'}
    ], mod);

    hook('android.net.ConnectivityManager', [
        {'methodName': 'getActiveNetworkInfo', 'action': action, 'messages': '获取网络状态信息'}
    ], mod);

    hook('java.net.InetSocketAddress', [
        {'methodName': 'getHostAddress', 'action': action, 'messages': '获取网络hostaddress信息'},
        {'methodName': 'getAddress', 'action': action, 'messages': '获取网络address信息'},
        {'methodName': 'getHostName', 'action': action, 'messages': '获取网络hostname信息'}
    ], mod);

    // ip地址
    try {
        var _WifiInfo = Java.use('android.net.wifi.WifiInfo');
        _WifiInfo.getIpAddress.implementation = function () {
            if (!g_enabledModules[mod] || g_hookDepth > 0) {
                return this.getIpAddress.apply(this, arguments);
            }
            g_hookDepth++;
            try {
                var temp = this.getIpAddress.apply(this, arguments);
                var _ip = new Array();
                _ip[0] = (temp >>> 24) >>> 0;
                _ip[1] = ((temp << 8) >>> 24) >>> 0;
                _ip[2] = (temp << 16) >>> 24;
                _ip[3] = (temp << 24) >>> 24;
                var _str = String(_ip[3]) + '.' + String(_ip[2]) + '.' + String(_ip[1]) + '.' + String(_ip[0]);
                alertSend(mod, action, '获取IP地址：' + _str, buildArgsString(arguments));
                return temp;
            } finally {
                g_hookDepth--;
            }
        };
    } catch (e) {
        console.log(e);
    }
}

// 获取蓝牙设备信息 -> bluetooth
function getBluetooth() {
    var mod = 'bluetooth';
    var action = '获取蓝牙设备信息';

    hook('android.bluetooth.BluetoothDevice', [
        {'methodName': 'getName', 'action': action, 'messages': '获取蓝牙设备名称'},
        {'methodName': 'getAddress', 'action': action, 'messages': '获取蓝牙设备mac'}
    ], mod);

    hook('android.bluetooth.BluetoothAdapter', [
        {'methodName': 'getName', 'action': action, 'messages': '获取蓝牙设备名称'}
    ], mod);
}

// 读写文件 -> file
function getFileMessage() {
    var mod = 'file';
    var action = '文件操作';

    hook('java.io.RandomAccessFile', [
        {'methodName': '$init', 'action': action, 'messages': 'RandomAccessFile写文件'}
    ], mod);
    hook('java.io.File', [
        {'methodName': 'mkdirs', 'action': action, 'messages': '尝试写入sdcard创建小米市场审核可能不通过'},
        {'methodName': 'mkdir', 'action': action, 'messages': '尝试写入sdcard创建小米市场审核可能不通过'}
    ], mod);
}

// 获取麦克风信息 -> media
function getMedia() {
    var mod = 'media';
    var action = '获取麦克风';

    hook('android.media.MediaRecorder', [
        {'methodName': 'start', 'action': action, 'messages': '获取麦克风'}
    ], mod);
    hook('android.media.AudioRecord', [
        {'methodName': 'startRecording', 'action': action, 'messages': '获取麦克风'}
    ], mod);
}

// 获取传感器信息 -> sensor
function getSensor() {
    var mod = 'sensor';
    var action = '获取传感器信息';

    hook('android.hardware.SensorManager', [
        {'methodName': 'getSensorList', 'action': action, 'messages': '获取传感器信息'}
    ], mod);
}

// 安装单条动态自定义规则（snake_case 字段，防重）
function installOneCustomRule(rule) {
    if (!rule || !rule.class_name || !rule.method_name) return false;
    var clsName = String(rule.class_name);
    var methodName = String(rule.method_name);
    if (methodName === '<init>') methodName = '$init';
    var ruleArgs = Array.isArray(rule.args) ? rule.args : [];
    var argsKey = '[]';
    try { argsKey = JSON.stringify(ruleArgs); } catch (e) { argsKey = '[]'; }
    var key = clsName + '#' + methodName + '#' + argsKey;
    if (g_installedCustomKeys[key]) {
        return true;
    }
    var rAction = rule.action || '用户自定义hook';
    var rMessages = rule.messages || rule.action || '';
    var ok = hookMethod(clsName, methodName, ruleArgs, rAction, rMessages, 'custom');
    if (ok) {
        g_installedCustomKeys[key] = true;
    } else {
        console.log('[camille] custom hook install failed: ' + key);
    }
    return ok;
}

// 自定义 Hook -> custom
function customHook() {
    var mod = 'custom';
    var action = '用户自定义hook';

    //自定义hook函数，可自行添加。格式如下：
    // hook('com.zhengjim.myapplication.HookTest', [
    //     {'methodName': 'getPassword', 'action': action, 'messages': '获取zhengjim密码'},
    //     {'methodName': 'getUser', 'action': action, 'messages': '获取zhengjim用户名'},
    // ], mod);

    for (var i = 0; i < g_customRules.length; i++) {
        try {
            installOneCustomRule(g_customRules[i]);
        } catch (e) {
            console.log('[camille] installOneCustomRule err: ' + e);
        }
    }
}

// 安装全部 12 个模块 hook，运行时是否告警由 g_enabledModules 软开关控制
function useModule() {
    var _module = {
        'permission': [checkRequestPermission],
        'phone': [getPhoneState],
        'system': [getSystemData],
        'app': [getPackageManager],
        'location': [getGSP],
        'network': [getNetwork],
        'camera': [getCamera],
        'bluetooth': [getBluetooth],
        'file': [getFileMessage],
        'media': [getMedia],
        'sensor': [getSensor],
        'custom': [customHook]
    };
    var installed = [];
    for (var i = 0; i < MODULE_NAMES.length; i++) {
        var name = MODULE_NAMES[i];
        g_currentModule = name;
        try {
            var fns = _module[name];
            for (var j = 0; j < fns.length; j++) {
                fns[j]();
            }
            installed.push(name);
        } catch (e) {
            console.log('[camille] module ' + name + ' install error: ' + e);
            safeSend({'type': 'module_error', 'module': name, 'error': String(e)});
        } finally {
            g_currentModule = '';
        }
    }
    return installed;
}

// 根据 init 的 modules 配置计算初始 g_enabledModules
function computeEnabledModules(modules) {
    var mType = 'all';
    var mData = [];
    if (modules && typeof modules === 'object') {
        mType = modules.type || 'all';
        if (Array.isArray(modules.data)) {
            mData = modules.data;
        } else if (typeof modules.data === 'string' && modules.data.length > 0) {
            mData = modules.data.split(',');
        }
    }
    for (var i = 0; i < mData.length; i++) {
        if (MODULE_NAMES.indexOf(mData[i]) === -1) {
            safeSend({'type': 'noFoundModule', 'data': mData[i]});
        }
    }
    var result = {};
    for (var j = 0; j < MODULE_NAMES.length; j++) {
        var name = MODULE_NAMES[j];
        if (mType === 'use') {
            result[name] = mData.indexOf(name) !== -1;
        } else if (mType === 'nouse') {
            result[name] = mData.indexOf(name) === -1;
        } else {
            result[name] = true;
        }
    }
    return result;
}

function handleHostMessage(msg) {
    if (!msg) return;
    // 兼容包装形式 {type:'message', payload:{...}}
    if (msg.type === 'message' && msg.payload && typeof msg.payload === 'object') {
        msg = msg.payload;
    }
    if (typeof msg !== 'object') return;

    if (msg.type === 'init') {
        if (g_initialized) {
            return;
        }
        g_initialized = true;
        g_pkgName = msg.pkg_name || '';
        g_enabledModules = computeEnabledModules(msg.modules);

        if (Array.isArray(msg.custom_hooks)) {
            for (var i = 0; i < msg.custom_hooks.length; i++) {
                g_customRules.push(msg.custom_hooks[i]);
            }
        }

        if (msg.bypass_tracerpid === true && !g_bypassInstalled) {
            try {
                ByPassTracerPid();
                g_bypassInstalled = true;
            } catch (e) {
                console.log('[camille] ByPassTracerPid err: ' + e);
            }
        }

        Java.perform(function () {
            var installed = [];
            try {
                installed = useModule();
            } catch (e) {
                console.log('[camille] useModule err: ' + e);
            }
            var androidVersion = '';
            try { androidVersion = String(Java.androidVersion); } catch (e) { androidVersion = ''; }
            safeSend({
                'type': 'loaded',
                'modules': installed,
                'android_version': androidVersion
            });
        });
    } else if (msg.type === 'set_module') {
        var mName = msg.name;
        if (mName) {
            g_enabledModules[mName] = !!msg.enable;
            safeSend({'type': 'module_switched', 'name': mName, 'enable': !!msg.enable});
        }
    } else if (msg.type === 'custom_add') {
        var rule = msg.rule;
        if (rule && rule.class_name && rule.method_name) {
            g_customRules.push(rule);
            Java.perform(function () {
                try {
                    installOneCustomRule(rule);
                } catch (e) {
                    console.log('[camille] custom_add err: ' + e);
                    safeSend({'type': 'module_error', 'module': 'custom', 'error': String(e)});
                }
            });
        }
    }
}

function startHostLoop() {
    recv(function (msg) {
        try {
            handleHostMessage(msg);
        } catch (e) {
            console.log('[camille] handle msg err: ' + e);
        }
        startHostLoop();
    });
}

// 脚本加载即启动持久监听并发送 ready
startHostLoop();
safeSend({'type': 'ready'});
