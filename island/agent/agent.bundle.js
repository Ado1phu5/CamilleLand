(()=>{var Xs=Object.create;var xt=Object.defineProperty;var ei=Object.getOwnPropertyDescriptor;var ti=Object.getOwnPropertyNames;var ni=Object.getPrototypeOf,ri=Object.prototype.hasOwnProperty;var oi=(t,e,n)=>e in t?xt(t,e,{enumerable:!0,configurable:!0,writable:!0,value:n}):t[e]=n;var Ot=(t,e)=>()=>(e||t((e={exports:{}}).exports,e),e.exports),si=(t,e)=>{for(var n in e)xt(t,n,{get:e[n],enumerable:!0})},ii=(t,e,n,r)=>{if(e&&typeof e=="object"||typeof e=="function")for(let o of ti(e))!ri.call(t,o)&&o!==n&&xt(t,o,{get:()=>e[o],enumerable:!(r=ei(e,o))||r.enumerable});return t};var ai=(t,e,n)=>(n=t!=null?Xs(ni(t)):{},ii(e||!t||!t.__esModule?xt(n,"default",{value:t,enumerable:!0}):n,t));var _e=(t,e,n)=>oi(t,typeof e!="symbol"?e+"":e,n);var Vo=Ot(en=>{"use strict";en.byteLength=Md;en.toByteArray=xd;en.fromByteArray=jd;var Ce=[],Se=[],Ld=typeof Uint8Array<"u"?Uint8Array:Array,mr="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";for(Ze=0,Bo=mr.length;Ze<Bo;++Ze)Ce[Ze]=mr[Ze],Se[mr.charCodeAt(Ze)]=Ze;var Ze,Bo;Se[45]=62;Se[95]=63;function zo(t){var e=t.length;if(e%4>0)throw new Error("Invalid string. Length must be a multiple of 4");var n=t.indexOf("=");n===-1&&(n=e);var r=n===e?0:4-n%4;return[n,r]}function Md(t){var e=zo(t),n=e[0],r=e[1];return(n+r)*3/4-r}function kd(t,e,n){return(e+n)*3/4-n}function xd(t){var e,n=zo(t),r=n[0],o=n[1],s=new Ld(kd(t,r,o)),i=0,c=o>0?r-4:r,a;for(a=0;a<c;a+=4)e=Se[t.charCodeAt(a)]<<18|Se[t.charCodeAt(a+1)]<<12|Se[t.charCodeAt(a+2)]<<6|Se[t.charCodeAt(a+3)],s[i++]=e>>16&255,s[i++]=e>>8&255,s[i++]=e&255;return o===2&&(e=Se[t.charCodeAt(a)]<<2|Se[t.charCodeAt(a+1)]>>4,s[i++]=e&255),o===1&&(e=Se[t.charCodeAt(a)]<<10|Se[t.charCodeAt(a+1)]<<4|Se[t.charCodeAt(a+2)]>>2,s[i++]=e>>8&255,s[i++]=e&255),s}function Od(t){return Ce[t>>18&63]+Ce[t>>12&63]+Ce[t>>6&63]+Ce[t&63]}function Pd(t,e,n){for(var r,o=[],s=e;s<n;s+=3)r=(t[s]<<16&16711680)+(t[s+1]<<8&65280)+(t[s+2]&255),o.push(Od(r));return o.join("")}function jd(t){for(var e,n=t.length,r=n%3,o=[],s=16383,i=0,c=n-r;i<c;i+=s)o.push(Pd(t,i,i+s>c?c:i+s));return r===1?(e=t[n-1],o.push(Ce[e>>2]+Ce[e<<4&63]+"==")):r===2&&(e=(t[n-2]<<8)+t[n-1],o.push(Ce[e>>10]+Ce[e>>4&63]+Ce[e<<2&63]+"=")),o.join("")}});var Jo=Ot(_r=>{_r.read=function(t,e,n,r,o){var s,i,c=o*8-r-1,a=(1<<c)-1,l=a>>1,d=-7,f=n?o-1:0,p=n?-1:1,u=t[e+f];for(f+=p,s=u&(1<<-d)-1,u>>=-d,d+=c;d>0;s=s*256+t[e+f],f+=p,d-=8);for(i=s&(1<<-d)-1,s>>=-d,d+=r;d>0;i=i*256+t[e+f],f+=p,d-=8);if(s===0)s=1-l;else{if(s===a)return i?NaN:(u?-1:1)*(1/0);i=i+Math.pow(2,r),s=s-l}return(u?-1:1)*i*Math.pow(2,s-r)};_r.write=function(t,e,n,r,o,s){var i,c,a,l=s*8-o-1,d=(1<<l)-1,f=d>>1,p=o===23?Math.pow(2,-24)-Math.pow(2,-77):0,u=r?0:s-1,m=r?1:-1,h=e<0||e===0&&1/e<0?1:0;for(e=Math.abs(e),isNaN(e)||e===1/0?(c=isNaN(e)?1:0,i=d):(i=Math.floor(Math.log(e)/Math.LN2),e*(a=Math.pow(2,-i))<1&&(i--,a*=2),i+f>=1?e+=p/a:e+=p*Math.pow(2,1-f),e*a>=2&&(i++,a/=2),i+f>=d?(c=0,i=d):i+f>=1?(c=(e*a-1)*Math.pow(2,o),i=i+f):(c=e*Math.pow(2,f-1)*Math.pow(2,o),i=0));o>=8;t[n+u]=c&255,u+=m,c/=256,o-=8);for(i=i<<o|c,l+=o;l>0;t[n+u]=i&255,u+=m,i/=256,l-=8);t[n+u-m]|=h*128}});var is=Ot(it=>{"use strict";var gr=Vo(),ot=Jo(),Go=typeof Symbol=="function"&&typeof Symbol.for=="function"?Symbol.for("nodejs.util.inspect.custom"):null;it.Buffer=y;it.SlowBuffer=zd;it.INSPECT_MAX_BYTES=50;var tn=2147483647;it.kMaxLength=tn;y.TYPED_ARRAY_SUPPORT=Rd();!y.TYPED_ARRAY_SUPPORT&&typeof console<"u"&&typeof console.error=="function"&&console.error("This browser lacks typed array (Uint8Array) support which is required by `buffer` v5.x. Use `buffer` v4.x if you require old browser support.");function Rd(){try{let t=new Uint8Array(1),e={foo:function(){return 42}};return Object.setPrototypeOf(e,Uint8Array.prototype),Object.setPrototypeOf(t,e),t.foo()===42}catch{return!1}}Object.defineProperty(y.prototype,"parent",{enumerable:!0,get:function(){if(y.isBuffer(this))return this.buffer}});Object.defineProperty(y.prototype,"offset",{enumerable:!0,get:function(){if(y.isBuffer(this))return this.byteOffset}});function Oe(t){if(t>tn)throw new RangeError('The value "'+t+'" is invalid for option "size"');let e=new Uint8Array(t);return Object.setPrototypeOf(e,y.prototype),e}function y(t,e,n){if(typeof t=="number"){if(typeof e=="string")throw new TypeError('The "string" argument must be of type string. Received type number');return Er(t)}return qo(t,e,n)}y.poolSize=8192;function qo(t,e,n){if(typeof t=="string")return Dd(t,e);if(ArrayBuffer.isView(t))return Ud(t);if(t==null)throw new TypeError("The first argument must be one of type string, Buffer, ArrayBuffer, Array, or Array-like Object. Received type "+typeof t);if(Te(t,ArrayBuffer)||t&&Te(t.buffer,ArrayBuffer)||typeof SharedArrayBuffer<"u"&&(Te(t,SharedArrayBuffer)||t&&Te(t.buffer,SharedArrayBuffer)))return br(t,e,n);if(typeof t=="number")throw new TypeError('The "value" argument must not be of type number. Received type number');let r=t.valueOf&&t.valueOf();if(r!=null&&r!==t)return y.from(r,e,n);let o=Bd(t);if(o)return o;if(typeof Symbol<"u"&&Symbol.toPrimitive!=null&&typeof t[Symbol.toPrimitive]=="function")return y.from(t[Symbol.toPrimitive]("string"),e,n);throw new TypeError("The first argument must be one of type string, Buffer, ArrayBuffer, Array, or Array-like Object. Received type "+typeof t)}y.from=function(t,e,n){return qo(t,e,n)};Object.setPrototypeOf(y.prototype,Uint8Array.prototype);Object.setPrototypeOf(y,Uint8Array);function Wo(t){if(typeof t!="number")throw new TypeError('"size" argument must be of type number');if(t<0)throw new RangeError('The value "'+t+'" is invalid for option "size"')}function Fd(t,e,n){return Wo(t),t<=0?Oe(t):e!==void 0?typeof n=="string"?Oe(t).fill(e,n):Oe(t).fill(e):Oe(t)}y.alloc=function(t,e,n){return Fd(t,e,n)};function Er(t){return Wo(t),Oe(t<0?0:Sr(t)|0)}y.allocUnsafe=function(t){return Er(t)};y.allocUnsafeSlow=function(t){return Er(t)};function Dd(t,e){if((typeof e!="string"||e==="")&&(e="utf8"),!y.isEncoding(e))throw new TypeError("Unknown encoding: "+e);let n=Ko(t,e)|0,r=Oe(n),o=r.write(t,e);return o!==n&&(r=r.slice(0,o)),r}function yr(t){let e=t.length<0?0:Sr(t.length)|0,n=Oe(e);for(let r=0;r<e;r+=1)n[r]=t[r]&255;return n}function Ud(t){if(Te(t,Uint8Array)){let e=new Uint8Array(t);return br(e.buffer,e.byteOffset,e.byteLength)}return yr(t)}function br(t,e,n){if(e<0||t.byteLength<e)throw new RangeError('"offset" is outside of buffer bounds');if(t.byteLength<e+(n||0))throw new RangeError('"length" is outside of buffer bounds');let r;return e===void 0&&n===void 0?r=new Uint8Array(t):n===void 0?r=new Uint8Array(t,e):r=new Uint8Array(t,e,n),Object.setPrototypeOf(r,y.prototype),r}function Bd(t){if(y.isBuffer(t)){let e=Sr(t.length)|0,n=Oe(e);return n.length===0||t.copy(n,0,0,e),n}if(t.length!==void 0)return typeof t.length!="number"||Ir(t.length)?Oe(0):yr(t);if(t.type==="Buffer"&&Array.isArray(t.data))return yr(t.data)}function Sr(t){if(t>=tn)throw new RangeError("Attempt to allocate Buffer larger than maximum size: 0x"+tn.toString(16)+" bytes");return t|0}function zd(t){return+t!=t&&(t=0),y.alloc(+t)}y.isBuffer=function(e){return e!=null&&e._isBuffer===!0&&e!==y.prototype};y.compare=function(e,n){if(Te(e,Uint8Array)&&(e=y.from(e,e.offset,e.byteLength)),Te(n,Uint8Array)&&(n=y.from(n,n.offset,n.byteLength)),!y.isBuffer(e)||!y.isBuffer(n))throw new TypeError('The "buf1", "buf2" arguments must be one of type Buffer or Uint8Array');if(e===n)return 0;let r=e.length,o=n.length;for(let s=0,i=Math.min(r,o);s<i;++s)if(e[s]!==n[s]){r=e[s],o=n[s];break}return r<o?-1:o<r?1:0};y.isEncoding=function(e){switch(String(e).toLowerCase()){case"hex":case"utf8":case"utf-8":case"ascii":case"latin1":case"binary":case"base64":case"ucs2":case"ucs-2":case"utf16le":case"utf-16le":return!0;default:return!1}};y.concat=function(e,n){if(!Array.isArray(e))throw new TypeError('"list" argument must be an Array of Buffers');if(e.length===0)return y.alloc(0);let r;if(n===void 0)for(n=0,r=0;r<e.length;++r)n+=e[r].length;let o=y.allocUnsafe(n),s=0;for(r=0;r<e.length;++r){let i=e[r];if(Te(i,Uint8Array))s+i.length>o.length?(y.isBuffer(i)||(i=y.from(i)),i.copy(o,s)):Uint8Array.prototype.set.call(o,i,s);else if(y.isBuffer(i))i.copy(o,s);else throw new TypeError('"list" argument must be an Array of Buffers');s+=i.length}return o};function Ko(t,e){if(y.isBuffer(t))return t.length;if(ArrayBuffer.isView(t)||Te(t,ArrayBuffer))return t.byteLength;if(typeof t!="string")throw new TypeError('The "string" argument must be one of type string, Buffer, or ArrayBuffer. Received type '+typeof t);let n=t.length,r=arguments.length>2&&arguments[2]===!0;if(!r&&n===0)return 0;let o=!1;for(;;)switch(e){case"ascii":case"latin1":case"binary":return n;case"utf8":case"utf-8":return vr(t).length;case"ucs2":case"ucs-2":case"utf16le":case"utf-16le":return n*2;case"hex":return n>>>1;case"base64":return ss(t).length;default:if(o)return r?-1:vr(t).length;e=(""+e).toLowerCase(),o=!0}}y.byteLength=Ko;function Vd(t,e,n){let r=!1;if((e===void 0||e<0)&&(e=0),e>this.length||((n===void 0||n>this.length)&&(n=this.length),n<=0)||(n>>>=0,e>>>=0,n<=e))return"";for(t||(t="utf8");;)switch(t){case"hex":return Yd(this,e,n);case"utf8":case"utf-8":return Yo(this,e,n);case"ascii":return Kd(this,e,n);case"latin1":case"binary":return Qd(this,e,n);case"base64":return qd(this,e,n);case"ucs2":case"ucs-2":case"utf16le":case"utf-16le":return Xd(this,e,n);default:if(r)throw new TypeError("Unknown encoding: "+t);t=(t+"").toLowerCase(),r=!0}}y.prototype._isBuffer=!0;function qe(t,e,n){let r=t[e];t[e]=t[n],t[n]=r}y.prototype.swap16=function(){let e=this.length;if(e%2!==0)throw new RangeError("Buffer size must be a multiple of 16-bits");for(let n=0;n<e;n+=2)qe(this,n,n+1);return this};y.prototype.swap32=function(){let e=this.length;if(e%4!==0)throw new RangeError("Buffer size must be a multiple of 32-bits");for(let n=0;n<e;n+=4)qe(this,n,n+3),qe(this,n+1,n+2);return this};y.prototype.swap64=function(){let e=this.length;if(e%8!==0)throw new RangeError("Buffer size must be a multiple of 64-bits");for(let n=0;n<e;n+=8)qe(this,n,n+7),qe(this,n+1,n+6),qe(this,n+2,n+5),qe(this,n+3,n+4);return this};y.prototype.toString=function(){let e=this.length;return e===0?"":arguments.length===0?Yo(this,0,e):Vd.apply(this,arguments)};y.prototype.toLocaleString=y.prototype.toString;y.prototype.equals=function(e){if(!y.isBuffer(e))throw new TypeError("Argument must be a Buffer");return this===e?!0:y.compare(this,e)===0};y.prototype.inspect=function(){let e="",n=it.INSPECT_MAX_BYTES;return e=this.toString("hex",0,n).replace(/(.{2})/g,"$1 ").trim(),this.length>n&&(e+=" ... "),"<Buffer "+e+">"};Go&&(y.prototype[Go]=y.prototype.inspect);y.prototype.compare=function(e,n,r,o,s){if(Te(e,Uint8Array)&&(e=y.from(e,e.offset,e.byteLength)),!y.isBuffer(e))throw new TypeError('The "target" argument must be one of type Buffer or Uint8Array. Received type '+typeof e);if(n===void 0&&(n=0),r===void 0&&(r=e?e.length:0),o===void 0&&(o=0),s===void 0&&(s=this.length),n<0||r>e.length||o<0||s>this.length)throw new RangeError("out of range index");if(o>=s&&n>=r)return 0;if(o>=s)return-1;if(n>=r)return 1;if(n>>>=0,r>>>=0,o>>>=0,s>>>=0,this===e)return 0;let i=s-o,c=r-n,a=Math.min(i,c),l=this.slice(o,s),d=e.slice(n,r);for(let f=0;f<a;++f)if(l[f]!==d[f]){i=l[f],c=d[f];break}return i<c?-1:c<i?1:0};function Qo(t,e,n,r,o){if(t.length===0)return-1;if(typeof n=="string"?(r=n,n=0):n>2147483647?n=2147483647:n<-2147483648&&(n=-2147483648),n=+n,Ir(n)&&(n=o?0:t.length-1),n<0&&(n=t.length+n),n>=t.length){if(o)return-1;n=t.length-1}else if(n<0)if(o)n=0;else return-1;if(typeof e=="string"&&(e=y.from(e,r)),y.isBuffer(e))return e.length===0?-1:$o(t,e,n,r,o);if(typeof e=="number")return e=e&255,typeof Uint8Array.prototype.indexOf=="function"?o?Uint8Array.prototype.indexOf.call(t,e,n):Uint8Array.prototype.lastIndexOf.call(t,e,n):$o(t,[e],n,r,o);throw new TypeError("val must be string, number or Buffer")}function $o(t,e,n,r,o){let s=1,i=t.length,c=e.length;if(r!==void 0&&(r=String(r).toLowerCase(),r==="ucs2"||r==="ucs-2"||r==="utf16le"||r==="utf-16le")){if(t.length<2||e.length<2)return-1;s=2,i/=2,c/=2,n/=2}function a(d,f){return s===1?d[f]:d.readUInt16BE(f*s)}let l;if(o){let d=-1;for(l=n;l<i;l++)if(a(t,l)===a(e,d===-1?0:l-d)){if(d===-1&&(d=l),l-d+1===c)return d*s}else d!==-1&&(l-=l-d),d=-1}else for(n+c>i&&(n=i-c),l=n;l>=0;l--){let d=!0;for(let f=0;f<c;f++)if(a(t,l+f)!==a(e,f)){d=!1;break}if(d)return l}return-1}y.prototype.includes=function(e,n,r){return this.indexOf(e,n,r)!==-1};y.prototype.indexOf=function(e,n,r){return Qo(this,e,n,r,!0)};y.prototype.lastIndexOf=function(e,n,r){return Qo(this,e,n,r,!1)};function Jd(t,e,n,r){n=Number(n)||0;let o=t.length-n;r?(r=Number(r),r>o&&(r=o)):r=o;let s=e.length;r>s/2&&(r=s/2);let i;for(i=0;i<r;++i){let c=parseInt(e.substr(i*2,2),16);if(Ir(c))return i;t[n+i]=c}return i}function Gd(t,e,n,r){return nn(vr(e,t.length-n),t,n,r)}function $d(t,e,n,r){return nn(ru(e),t,n,r)}function Hd(t,e,n,r){return nn(ss(e),t,n,r)}function Zd(t,e,n,r){return nn(ou(e,t.length-n),t,n,r)}y.prototype.write=function(e,n,r,o){if(n===void 0)o="utf8",r=this.length,n=0;else if(r===void 0&&typeof n=="string")o=n,r=this.length,n=0;else if(isFinite(n))n=n>>>0,isFinite(r)?(r=r>>>0,o===void 0&&(o="utf8")):(o=r,r=void 0);else throw new Error("Buffer.write(string, encoding, offset[, length]) is no longer supported");let s=this.length-n;if((r===void 0||r>s)&&(r=s),e.length>0&&(r<0||n<0)||n>this.length)throw new RangeError("Attempt to write outside buffer bounds");o||(o="utf8");let i=!1;for(;;)switch(o){case"hex":return Jd(this,e,n,r);case"utf8":case"utf-8":return Gd(this,e,n,r);case"ascii":case"latin1":case"binary":return $d(this,e,n,r);case"base64":return Hd(this,e,n,r);case"ucs2":case"ucs-2":case"utf16le":case"utf-16le":return Zd(this,e,n,r);default:if(i)throw new TypeError("Unknown encoding: "+o);o=(""+o).toLowerCase(),i=!0}};y.prototype.toJSON=function(){return{type:"Buffer",data:Array.prototype.slice.call(this._arr||this,0)}};function qd(t,e,n){return e===0&&n===t.length?gr.fromByteArray(t):gr.fromByteArray(t.slice(e,n))}function Yo(t,e,n){n=Math.min(t.length,n);let r=[],o=e;for(;o<n;){let s=t[o],i=null,c=s>239?4:s>223?3:s>191?2:1;if(o+c<=n){let a,l,d,f;switch(c){case 1:s<128&&(i=s);break;case 2:a=t[o+1],(a&192)===128&&(f=(s&31)<<6|a&63,f>127&&(i=f));break;case 3:a=t[o+1],l=t[o+2],(a&192)===128&&(l&192)===128&&(f=(s&15)<<12|(a&63)<<6|l&63,f>2047&&(f<55296||f>57343)&&(i=f));break;case 4:a=t[o+1],l=t[o+2],d=t[o+3],(a&192)===128&&(l&192)===128&&(d&192)===128&&(f=(s&15)<<18|(a&63)<<12|(l&63)<<6|d&63,f>65535&&f<1114112&&(i=f))}}i===null?(i=65533,c=1):i>65535&&(i-=65536,r.push(i>>>10&1023|55296),i=56320|i&1023),r.push(i),o+=c}return Wd(r)}var Ho=4096;function Wd(t){let e=t.length;if(e<=Ho)return String.fromCharCode.apply(String,t);let n="",r=0;for(;r<e;)n+=String.fromCharCode.apply(String,t.slice(r,r+=Ho));return n}function Kd(t,e,n){let r="";n=Math.min(t.length,n);for(let o=e;o<n;++o)r+=String.fromCharCode(t[o]&127);return r}function Qd(t,e,n){let r="";n=Math.min(t.length,n);for(let o=e;o<n;++o)r+=String.fromCharCode(t[o]);return r}function Yd(t,e,n){let r=t.length;(!e||e<0)&&(e=0),(!n||n<0||n>r)&&(n=r);let o="";for(let s=e;s<n;++s)o+=su[t[s]];return o}function Xd(t,e,n){let r=t.slice(e,n),o="";for(let s=0;s<r.length-1;s+=2)o+=String.fromCharCode(r[s]+r[s+1]*256);return o}y.prototype.slice=function(e,n){let r=this.length;e=~~e,n=n===void 0?r:~~n,e<0?(e+=r,e<0&&(e=0)):e>r&&(e=r),n<0?(n+=r,n<0&&(n=0)):n>r&&(n=r),n<e&&(n=e);let o=this.subarray(e,n);return Object.setPrototypeOf(o,y.prototype),o};function ie(t,e,n){if(t%1!==0||t<0)throw new RangeError("offset is not uint");if(t+e>n)throw new RangeError("Trying to access beyond buffer length")}y.prototype.readUintLE=y.prototype.readUIntLE=function(e,n,r){e=e>>>0,n=n>>>0,r||ie(e,n,this.length);let o=this[e],s=1,i=0;for(;++i<n&&(s*=256);)o+=this[e+i]*s;return o};y.prototype.readUintBE=y.prototype.readUIntBE=function(e,n,r){e=e>>>0,n=n>>>0,r||ie(e,n,this.length);let o=this[e+--n],s=1;for(;n>0&&(s*=256);)o+=this[e+--n]*s;return o};y.prototype.readUint8=y.prototype.readUInt8=function(e,n){return e=e>>>0,n||ie(e,1,this.length),this[e]};y.prototype.readUint16LE=y.prototype.readUInt16LE=function(e,n){return e=e>>>0,n||ie(e,2,this.length),this[e]|this[e+1]<<8};y.prototype.readUint16BE=y.prototype.readUInt16BE=function(e,n){return e=e>>>0,n||ie(e,2,this.length),this[e]<<8|this[e+1]};y.prototype.readUint32LE=y.prototype.readUInt32LE=function(e,n){return e=e>>>0,n||ie(e,4,this.length),(this[e]|this[e+1]<<8|this[e+2]<<16)+this[e+3]*16777216};y.prototype.readUint32BE=y.prototype.readUInt32BE=function(e,n){return e=e>>>0,n||ie(e,4,this.length),this[e]*16777216+(this[e+1]<<16|this[e+2]<<8|this[e+3])};y.prototype.readBigUInt64LE=De(function(e){e=e>>>0,st(e,"offset");let n=this[e],r=this[e+7];(n===void 0||r===void 0)&&It(e,this.length-8);let o=n+this[++e]*2**8+this[++e]*2**16+this[++e]*2**24,s=this[++e]+this[++e]*2**8+this[++e]*2**16+r*2**24;return BigInt(o)+(BigInt(s)<<BigInt(32))});y.prototype.readBigUInt64BE=De(function(e){e=e>>>0,st(e,"offset");let n=this[e],r=this[e+7];(n===void 0||r===void 0)&&It(e,this.length-8);let o=n*2**24+this[++e]*2**16+this[++e]*2**8+this[++e],s=this[++e]*2**24+this[++e]*2**16+this[++e]*2**8+r;return(BigInt(o)<<BigInt(32))+BigInt(s)});y.prototype.readIntLE=function(e,n,r){e=e>>>0,n=n>>>0,r||ie(e,n,this.length);let o=this[e],s=1,i=0;for(;++i<n&&(s*=256);)o+=this[e+i]*s;return s*=128,o>=s&&(o-=Math.pow(2,8*n)),o};y.prototype.readIntBE=function(e,n,r){e=e>>>0,n=n>>>0,r||ie(e,n,this.length);let o=n,s=1,i=this[e+--o];for(;o>0&&(s*=256);)i+=this[e+--o]*s;return s*=128,i>=s&&(i-=Math.pow(2,8*n)),i};y.prototype.readInt8=function(e,n){return e=e>>>0,n||ie(e,1,this.length),this[e]&128?(255-this[e]+1)*-1:this[e]};y.prototype.readInt16LE=function(e,n){e=e>>>0,n||ie(e,2,this.length);let r=this[e]|this[e+1]<<8;return r&32768?r|4294901760:r};y.prototype.readInt16BE=function(e,n){e=e>>>0,n||ie(e,2,this.length);let r=this[e+1]|this[e]<<8;return r&32768?r|4294901760:r};y.prototype.readInt32LE=function(e,n){return e=e>>>0,n||ie(e,4,this.length),this[e]|this[e+1]<<8|this[e+2]<<16|this[e+3]<<24};y.prototype.readInt32BE=function(e,n){return e=e>>>0,n||ie(e,4,this.length),this[e]<<24|this[e+1]<<16|this[e+2]<<8|this[e+3]};y.prototype.readBigInt64LE=De(function(e){e=e>>>0,st(e,"offset");let n=this[e],r=this[e+7];(n===void 0||r===void 0)&&It(e,this.length-8);let o=this[e+4]+this[e+5]*2**8+this[e+6]*2**16+(r<<24);return(BigInt(o)<<BigInt(32))+BigInt(n+this[++e]*2**8+this[++e]*2**16+this[++e]*2**24)});y.prototype.readBigInt64BE=De(function(e){e=e>>>0,st(e,"offset");let n=this[e],r=this[e+7];(n===void 0||r===void 0)&&It(e,this.length-8);let o=(n<<24)+this[++e]*2**16+this[++e]*2**8+this[++e];return(BigInt(o)<<BigInt(32))+BigInt(this[++e]*2**24+this[++e]*2**16+this[++e]*2**8+r)});y.prototype.readFloatLE=function(e,n){return e=e>>>0,n||ie(e,4,this.length),ot.read(this,e,!0,23,4)};y.prototype.readFloatBE=function(e,n){return e=e>>>0,n||ie(e,4,this.length),ot.read(this,e,!1,23,4)};y.prototype.readDoubleLE=function(e,n){return e=e>>>0,n||ie(e,8,this.length),ot.read(this,e,!0,52,8)};y.prototype.readDoubleBE=function(e,n){return e=e>>>0,n||ie(e,8,this.length),ot.read(this,e,!1,52,8)};function he(t,e,n,r,o,s){if(!y.isBuffer(t))throw new TypeError('"buffer" argument must be a Buffer instance');if(e>o||e<s)throw new RangeError('"value" argument is out of bounds');if(n+r>t.length)throw new RangeError("Index out of range")}y.prototype.writeUintLE=y.prototype.writeUIntLE=function(e,n,r,o){if(e=+e,n=n>>>0,r=r>>>0,!o){let c=Math.pow(2,8*r)-1;he(this,e,n,r,c,0)}let s=1,i=0;for(this[n]=e&255;++i<r&&(s*=256);)this[n+i]=e/s&255;return n+r};y.prototype.writeUintBE=y.prototype.writeUIntBE=function(e,n,r,o){if(e=+e,n=n>>>0,r=r>>>0,!o){let c=Math.pow(2,8*r)-1;he(this,e,n,r,c,0)}let s=r-1,i=1;for(this[n+s]=e&255;--s>=0&&(i*=256);)this[n+s]=e/i&255;return n+r};y.prototype.writeUint8=y.prototype.writeUInt8=function(e,n,r){return e=+e,n=n>>>0,r||he(this,e,n,1,255,0),this[n]=e&255,n+1};y.prototype.writeUint16LE=y.prototype.writeUInt16LE=function(e,n,r){return e=+e,n=n>>>0,r||he(this,e,n,2,65535,0),this[n]=e&255,this[n+1]=e>>>8,n+2};y.prototype.writeUint16BE=y.prototype.writeUInt16BE=function(e,n,r){return e=+e,n=n>>>0,r||he(this,e,n,2,65535,0),this[n]=e>>>8,this[n+1]=e&255,n+2};y.prototype.writeUint32LE=y.prototype.writeUInt32LE=function(e,n,r){return e=+e,n=n>>>0,r||he(this,e,n,4,4294967295,0),this[n+3]=e>>>24,this[n+2]=e>>>16,this[n+1]=e>>>8,this[n]=e&255,n+4};y.prototype.writeUint32BE=y.prototype.writeUInt32BE=function(e,n,r){return e=+e,n=n>>>0,r||he(this,e,n,4,4294967295,0),this[n]=e>>>24,this[n+1]=e>>>16,this[n+2]=e>>>8,this[n+3]=e&255,n+4};function Xo(t,e,n,r,o){os(e,r,o,t,n,7);let s=Number(e&BigInt(4294967295));t[n++]=s,s=s>>8,t[n++]=s,s=s>>8,t[n++]=s,s=s>>8,t[n++]=s;let i=Number(e>>BigInt(32)&BigInt(4294967295));return t[n++]=i,i=i>>8,t[n++]=i,i=i>>8,t[n++]=i,i=i>>8,t[n++]=i,n}function es(t,e,n,r,o){os(e,r,o,t,n,7);let s=Number(e&BigInt(4294967295));t[n+7]=s,s=s>>8,t[n+6]=s,s=s>>8,t[n+5]=s,s=s>>8,t[n+4]=s;let i=Number(e>>BigInt(32)&BigInt(4294967295));return t[n+3]=i,i=i>>8,t[n+2]=i,i=i>>8,t[n+1]=i,i=i>>8,t[n]=i,n+8}y.prototype.writeBigUInt64LE=De(function(e,n=0){return Xo(this,e,n,BigInt(0),BigInt("0xffffffffffffffff"))});y.prototype.writeBigUInt64BE=De(function(e,n=0){return es(this,e,n,BigInt(0),BigInt("0xffffffffffffffff"))});y.prototype.writeIntLE=function(e,n,r,o){if(e=+e,n=n>>>0,!o){let a=Math.pow(2,8*r-1);he(this,e,n,r,a-1,-a)}let s=0,i=1,c=0;for(this[n]=e&255;++s<r&&(i*=256);)e<0&&c===0&&this[n+s-1]!==0&&(c=1),this[n+s]=(e/i>>0)-c&255;return n+r};y.prototype.writeIntBE=function(e,n,r,o){if(e=+e,n=n>>>0,!o){let a=Math.pow(2,8*r-1);he(this,e,n,r,a-1,-a)}let s=r-1,i=1,c=0;for(this[n+s]=e&255;--s>=0&&(i*=256);)e<0&&c===0&&this[n+s+1]!==0&&(c=1),this[n+s]=(e/i>>0)-c&255;return n+r};y.prototype.writeInt8=function(e,n,r){return e=+e,n=n>>>0,r||he(this,e,n,1,127,-128),e<0&&(e=255+e+1),this[n]=e&255,n+1};y.prototype.writeInt16LE=function(e,n,r){return e=+e,n=n>>>0,r||he(this,e,n,2,32767,-32768),this[n]=e&255,this[n+1]=e>>>8,n+2};y.prototype.writeInt16BE=function(e,n,r){return e=+e,n=n>>>0,r||he(this,e,n,2,32767,-32768),this[n]=e>>>8,this[n+1]=e&255,n+2};y.prototype.writeInt32LE=function(e,n,r){return e=+e,n=n>>>0,r||he(this,e,n,4,2147483647,-2147483648),this[n]=e&255,this[n+1]=e>>>8,this[n+2]=e>>>16,this[n+3]=e>>>24,n+4};y.prototype.writeInt32BE=function(e,n,r){return e=+e,n=n>>>0,r||he(this,e,n,4,2147483647,-2147483648),e<0&&(e=4294967295+e+1),this[n]=e>>>24,this[n+1]=e>>>16,this[n+2]=e>>>8,this[n+3]=e&255,n+4};y.prototype.writeBigInt64LE=De(function(e,n=0){return Xo(this,e,n,-BigInt("0x8000000000000000"),BigInt("0x7fffffffffffffff"))});y.prototype.writeBigInt64BE=De(function(e,n=0){return es(this,e,n,-BigInt("0x8000000000000000"),BigInt("0x7fffffffffffffff"))});function ts(t,e,n,r,o,s){if(n+r>t.length)throw new RangeError("Index out of range");if(n<0)throw new RangeError("Index out of range")}function ns(t,e,n,r,o){return e=+e,n=n>>>0,o||ts(t,e,n,4,34028234663852886e22,-34028234663852886e22),ot.write(t,e,n,r,23,4),n+4}y.prototype.writeFloatLE=function(e,n,r){return ns(this,e,n,!0,r)};y.prototype.writeFloatBE=function(e,n,r){return ns(this,e,n,!1,r)};function rs(t,e,n,r,o){return e=+e,n=n>>>0,o||ts(t,e,n,8,17976931348623157e292,-17976931348623157e292),ot.write(t,e,n,r,52,8),n+8}y.prototype.writeDoubleLE=function(e,n,r){return rs(this,e,n,!0,r)};y.prototype.writeDoubleBE=function(e,n,r){return rs(this,e,n,!1,r)};y.prototype.copy=function(e,n,r,o){if(!y.isBuffer(e))throw new TypeError("argument should be a Buffer");if(r||(r=0),!o&&o!==0&&(o=this.length),n>=e.length&&(n=e.length),n||(n=0),o>0&&o<r&&(o=r),o===r||e.length===0||this.length===0)return 0;if(n<0)throw new RangeError("targetStart out of bounds");if(r<0||r>=this.length)throw new RangeError("Index out of range");if(o<0)throw new RangeError("sourceEnd out of bounds");o>this.length&&(o=this.length),e.length-n<o-r&&(o=e.length-n+r);let s=o-r;return this===e&&typeof Uint8Array.prototype.copyWithin=="function"?this.copyWithin(n,r,o):Uint8Array.prototype.set.call(e,this.subarray(r,o),n),s};y.prototype.fill=function(e,n,r,o){if(typeof e=="string"){if(typeof n=="string"?(o=n,n=0,r=this.length):typeof r=="string"&&(o=r,r=this.length),o!==void 0&&typeof o!="string")throw new TypeError("encoding must be a string");if(typeof o=="string"&&!y.isEncoding(o))throw new TypeError("Unknown encoding: "+o);if(e.length===1){let i=e.charCodeAt(0);(o==="utf8"&&i<128||o==="latin1")&&(e=i)}}else typeof e=="number"?e=e&255:typeof e=="boolean"&&(e=Number(e));if(n<0||this.length<n||this.length<r)throw new RangeError("Out of range index");if(r<=n)return this;n=n>>>0,r=r===void 0?this.length:r>>>0,e||(e=0);let s;if(typeof e=="number")for(s=n;s<r;++s)this[s]=e;else{let i=y.isBuffer(e)?e:y.from(e,o),c=i.length;if(c===0)throw new TypeError('The value "'+e+'" is invalid for argument "value"');for(s=0;s<r-n;++s)this[s+n]=i[s%c]}return this};var rt={};function wr(t,e,n){rt[t]=class extends n{constructor(){super(),Object.defineProperty(this,"message",{value:e.apply(this,arguments),writable:!0,configurable:!0}),this.name=`${this.name} [${t}]`,this.stack,delete this.name}get code(){return t}set code(o){Object.defineProperty(this,"code",{configurable:!0,enumerable:!0,value:o,writable:!0})}toString(){return`${this.name} [${t}]: ${this.message}`}}}wr("ERR_BUFFER_OUT_OF_BOUNDS",function(t){return t?`${t} is outside of buffer bounds`:"Attempt to access memory outside buffer bounds"},RangeError);wr("ERR_INVALID_ARG_TYPE",function(t,e){return`The "${t}" argument must be of type number. Received type ${typeof e}`},TypeError);wr("ERR_OUT_OF_RANGE",function(t,e,n){let r=`The value of "${t}" is out of range.`,o=n;return Number.isInteger(n)&&Math.abs(n)>2**32?o=Zo(String(n)):typeof n=="bigint"&&(o=String(n),(n>BigInt(2)**BigInt(32)||n<-(BigInt(2)**BigInt(32)))&&(o=Zo(o)),o+="n"),r+=` It must be ${e}. Received ${o}`,r},RangeError);function Zo(t){let e="",n=t.length,r=t[0]==="-"?1:0;for(;n>=r+4;n-=3)e=`_${t.slice(n-3,n)}${e}`;return`${t.slice(0,n)}${e}`}function eu(t,e,n){st(e,"offset"),(t[e]===void 0||t[e+n]===void 0)&&It(e,t.length-(n+1))}function os(t,e,n,r,o,s){if(t>n||t<e){let i=typeof e=="bigint"?"n":"",c;throw s>3?e===0||e===BigInt(0)?c=`>= 0${i} and < 2${i} ** ${(s+1)*8}${i}`:c=`>= -(2${i} ** ${(s+1)*8-1}${i}) and < 2 ** ${(s+1)*8-1}${i}`:c=`>= ${e}${i} and <= ${n}${i}`,new rt.ERR_OUT_OF_RANGE("value",c,t)}eu(r,o,s)}function st(t,e){if(typeof t!="number")throw new rt.ERR_INVALID_ARG_TYPE(e,"number",t)}function It(t,e,n){throw Math.floor(t)!==t?(st(t,n),new rt.ERR_OUT_OF_RANGE(n||"offset","an integer",t)):e<0?new rt.ERR_BUFFER_OUT_OF_BOUNDS:new rt.ERR_OUT_OF_RANGE(n||"offset",`>= ${n?1:0} and <= ${e}`,t)}var tu=/[^+/0-9A-Za-z-_]/g;function nu(t){if(t=t.split("=")[0],t=t.trim().replace(tu,""),t.length<2)return"";for(;t.length%4!==0;)t=t+"=";return t}function vr(t,e){e=e||1/0;let n,r=t.length,o=null,s=[];for(let i=0;i<r;++i){if(n=t.charCodeAt(i),n>55295&&n<57344){if(!o){if(n>56319){(e-=3)>-1&&s.push(239,191,189);continue}else if(i+1===r){(e-=3)>-1&&s.push(239,191,189);continue}o=n;continue}if(n<56320){(e-=3)>-1&&s.push(239,191,189),o=n;continue}n=(o-55296<<10|n-56320)+65536}else o&&(e-=3)>-1&&s.push(239,191,189);if(o=null,n<128){if((e-=1)<0)break;s.push(n)}else if(n<2048){if((e-=2)<0)break;s.push(n>>6|192,n&63|128)}else if(n<65536){if((e-=3)<0)break;s.push(n>>12|224,n>>6&63|128,n&63|128)}else if(n<1114112){if((e-=4)<0)break;s.push(n>>18|240,n>>12&63|128,n>>6&63|128,n&63|128)}else throw new Error("Invalid code point")}return s}function ru(t){let e=[];for(let n=0;n<t.length;++n)e.push(t.charCodeAt(n)&255);return e}function ou(t,e){let n,r,o,s=[];for(let i=0;i<t.length&&!((e-=2)<0);++i)n=t.charCodeAt(i),r=n>>8,o=n%256,s.push(o),s.push(r);return s}function ss(t){return gr.toByteArray(nu(t))}function nn(t,e,n,r){let o;for(o=0;o<r&&!(o+n>=e.length||o>=t.length);++o)e[o+n]=t[o];return o}function Te(t,e){return t instanceof e||t!=null&&t.constructor!=null&&t.constructor.name!=null&&t.constructor.name===e.name}function Ir(t){return t!==t}var su=(function(){let t="0123456789abcdef",e=new Array(256);for(let n=0;n<16;++n){let r=n*16;for(let o=0;o<16;++o)e[r+o]=t[n]+t[o]}return e})();function De(t){return typeof BigInt>"u"?iu:t}function iu(){throw new Error("BigInt not supported")}});var Ks=Ot(()=>{var Qe=["permission","phone","system","app","location","network","camera","bluetooth","file","media","sensor","custom"],je={};for(cn=0;cn<Qe.length;cn++)je[Qe[cn]]=!0;var cn,$r="",Vs=!1,Lt="",fe=0,dn=[],Js={},ln={},Gs=!1;function wf(t,e){try{if(typeof Process<"u"&&Process.getModuleByName){var n=Process.getModuleByName(t);if(n&&n.findExportByName)return n.findExportByName(e)}}catch{}try{if(typeof Module<"u"&&Module.findExportByName)return Module.findExportByName(t,e)}catch{}return null}function If(t){try{if(t&&typeof t.readUtf8String=="function")return t.readUtf8String()}catch{}try{return Memory.readUtf8String(t)}catch{}return null}function Af(t,e){try{if(t&&typeof t.writeUtf8String=="function"){t.writeUtf8String(e);return}}catch{}try{Memory.writeUtf8String(t,e)}catch{}}var Nf=function(){var t=wf("libc.so","fgets");if(!t){console.log("[camille] fgets not found, skip ByPassTracerPid");return}var e=new NativeFunction(t,"pointer",["pointer","int","pointer"]);Interceptor.replace(t,new NativeCallback(function(n,r,o){var s=e(n,r,o),i=If(n);return i&&i.indexOf("TracerPid:")>-1&&Af(n,"TracerPid:	0"),s},"pointer",["pointer","int","pointer"]))};function Cf(){var t="";try{var e=Java.use("java.lang.Exception"),n=e.$new("Exception"),r=n.getStackTrace();if(r!=null)for(var o=0;o<r.length;o++)t+="   "+r[o].toString()+`\r
`;n.$dispose()}catch{t=""}return t}function Tt(t){return t<10?"0"+t:""+t}function $s(){var t=new Date;return t.getFullYear()+"-"+Tt(t.getMonth()+1)+"-"+Tt(t.getDate())+" "+Tt(t.getHours())+":"+Tt(t.getMinutes())+":"+Tt(t.getSeconds())}function Zs(t){if(t===void 0)return"undefined";if(t===null)return"null";try{var e=JSON.stringify(t);if(typeof e=="string")return e}catch{}try{return String(t)}catch{return"[unprintable]"}}function Mt(t){if(!t||t.length===0)return"\u65E0\u53C2\u6570";for(var e=[],n=0;n<t.length;n++)e.push("\u53C2\u6570"+n+"\uFF1A"+Zs(t[n]));return e.join(`\r
`)}function Hs(t,e){if(!Array.isArray(t)||t.length===0)return!0;for(var n=[],r=0;r<e.length;r++)n.push(e[r]);for(var o=0;o<t.length;o++){for(var s=t[o],i=!1,c=0;c<n.length;c++){var a;try{a=String(n[c])}catch{a=""}var l;try{l=String(s)}catch{l=""}if(a===l){i=!0;break}}if(!i)return!1}return!0}function ze(t){try{send(t)}catch(e){console.log("[camille] send err: "+e)}}function Be(t,e,n,r){try{if(!je[t])return}catch{return}var o=String(t)+"|"+String(e),s=ln[o];if(s)s.count++;else{var i="",c=n,a=r;try{c=typeof n=="function"?n():n}catch{c=String(n)}try{a=typeof r=="function"?r():r}catch{a="\u65E0\u53C2\u6570"}try{i=Cf()}catch{i=""}typeof i!="string"&&(i=""),typeof c!="string"&&(c=String(c||"")),typeof a!="string"&&(a=String(a||"\u65E0\u53C2\u6570"));var l={module:t,action:e,messages:c,arg:a,stacks:i};ze({type:"notice",module:l.module,time:$s(),ts_ms:new Date().getTime(),action:l.action,messages:l.messages,arg:l.arg,stacks:l.stacks,count:1}),s={count:0,payload:l,timer:setTimeout(function(){var d=ln[o];delete ln[o],d&&d.count>0&&ze({type:"notice",module:d.payload.module,time:$s(),ts_ms:new Date().getTime(),action:d.payload.action,messages:d.payload.messages,arg:d.payload.arg,stacks:d.payload.stacks,count:d.count})},200)},ln[o]=s}}Array.isArray||(Array.isArray=function(t){return Object.prototype.toString.call(t)==="[object Array]"});function Hr(t,e,n,r,o,s){var i;try{i=Java.use(t)}catch{return!1}var c=s||Lt||"",a=e,l=n,d=r,f=o;if(a==="<init>"&&(a="$init"),a=="$init")try{for(var p=i.$init.overloads.length,u=0;u<p;u++)i.$init.overloads[u].implementation=function(){if(!je[c]||fe>0)return this.$init.apply(this,arguments);if(!Hs(l,arguments))return this.$init.apply(this,arguments);fe++;try{var m=this.$init.apply(this,arguments),h=arguments;return Be(c,d,f,function(){return Mt(h)}),m}finally{fe--}}}catch(m){return console.log("[camille] hook $init err: "+m),!1}else try{for(var p=i[a].overloads.length,u=0;u<p;u++)i[a].overloads[u].implementation=function(){if(!je[c]||fe>0)return this[a].apply(this,arguments);if(!Hs(l,arguments))return this[a].apply(this,arguments);fe++;try{var _=this[a].apply(this,arguments),g=arguments;return Be(c,d,f,function(){return Mt(g)}),_}finally{fe--}}}catch(m){return console.log("[camille] hook("+a+") \u65B9\u6CD5\u5931\u8D25\uFF0C\u8BF7\u68C0\u67E5\u8BE5\u65B9\u6CD5\u662F\u5426\u5B58\u5728: "+m),!1}return!0}function U(t,e,n){var r=n||Lt||"",o;try{o=Java.use(t)}catch{return!1}var s=[];try{s=o.class.getDeclaredMethods()}catch{s=[]}return e.forEach(function(i){if(!(!i||!i.methodName)){if(i.methodName=="$init"){Hr(t,i.methodName,i.args,i.action,i.messages,r);return}for(var c=0;c<s.length;c++){var a="";try{a=s[c].toString()}catch{continue}if(a.indexOf("."+i.methodName+"(")!=-1){Hr(t,i.methodName,i.args,i.action,i.messages,r);break}}}}),!0}function Gr(t,e,n){var r=n||Lt||"app",o=t,s=e,i;try{i=Java.use("android.app.ApplicationPackageManager");for(var c=i[o].overloads.length,a=0;a<c;a++)i[o].overloads[a].implementation=function(){if(!je[r]||fe>0)return this[o].apply(this,arguments);fe++;try{var l=this[o].apply(this,arguments);if(arguments.length>0&&$r&&String(arguments[0])===String($r))return l;var d=arguments,f=l;return Be(r,s,function(){return o+"\u83B7\u53D6\u7684\u6570\u636E\u4E3A\uFF1A"+Zs(f)},function(){return Mt(d)}),l}finally{fe--}}}catch(l){return console.log("[camille] hookApplicationPackageManagerExceptSelf err: "+l),!1}return!0}function Tf(){var t="permission",e="\u7533\u8BF7\u6743\u9650";U("android.support.v4.app.ActivityCompat",[{methodName:"requestPermissions",action:e,messages:'\u7533\u8BF7\u5177\u4F53\u6743\u9650\u770B"\u53C2\u65701"'}],t),U("androidx.core.app.ActivityCompat",[{methodName:"requestPermissions",action:e,messages:'\u7533\u8BF7\u5177\u4F53\u6743\u9650\u770B"\u53C2\u65701"'}],t),U("android.app.Activity",[{methodName:"requestPermissions",action:e,messages:'\u7533\u8BF7\u5177\u4F53\u6743\u9650\u770B"\u53C2\u65701"'}],t)}function Lf(){var t="phone",e="\u83B7\u53D6\u7535\u8BDD\u76F8\u5173\u4FE1\u606F";U("android.telephony.TelephonyManager",[{methodName:"getDeviceId",action:e,messages:"\u83B7\u53D6IMEI"},{methodName:"getImei",action:e,messages:"\u83B7\u53D6IMEI"},{methodName:"getMeid",action:e,messages:"\u83B7\u53D6MEID"},{methodName:"getLine1Number",action:e,messages:"\u83B7\u53D6\u7535\u8BDD\u53F7\u7801\u6807\u8BC6\u7B26"},{methodName:"getSimSerialNumber",action:e,messages:"\u83B7\u53D6IMSI/iccid"},{methodName:"getSubscriberId",action:e,messages:"\u83B7\u53D6IMSI"},{methodName:"getSimOperator",action:e,messages:"\u83B7\u53D6MCC/MNC"},{methodName:"getNetworkOperator",action:e,messages:"\u83B7\u53D6MCC/MNC"},{methodName:"getSimCountryIso",action:e,messages:"\u83B7\u53D6SIM\u5361\u56FD\u5BB6\u4EE3\u7801"},{methodName:"getCellLocation",action:e,messages:"\u83B7\u53D6\u7535\u8BDD\u5F53\u524D\u4F4D\u7F6E\u4FE1\u606F"},{methodName:"getAllCellInfo",action:e,messages:"\u83B7\u53D6\u7535\u8BDD\u5F53\u524D\u4F4D\u7F6E\u4FE1\u606F"},{methodName:"requestCellInfoUpdate",action:e,messages:"\u83B7\u53D6\u57FA\u7AD9\u4FE1\u606F"},{methodName:"getServiceState",action:e,messages:"\u83B7\u53D6sim\u5361\u662F\u5426\u53EF\u7528"}],t),U("android.telephony.cdma.CdmaCellLocation",[{methodName:"getBaseStationId",action:e,messages:"\u83B7\u53D6\u57FA\u7AD9cid\u4FE1\u606F"},{methodName:"getNetworkId",action:e,messages:"\u83B7\u53D6\u57FA\u7AD9lac\u4FE1\u606F"}],t),U("android.telephony.gsm.GsmCellLocation",[{methodName:"getCid",action:e,messages:"\u83B7\u53D6\u57FA\u7AD9cid\u4FE1\u606F"},{methodName:"getLac",action:e,messages:"\u83B7\u53D6\u57FA\u7AD9lac\u4FE1\u606F"}],t),U("android.telephony.SmsManager",[{methodName:"sendTextMessageInternal",action:e,messages:"\u83B7\u53D6\u77ED\u4FE1\u4FE1\u606F-\u53D1\u9001\u77ED\u4FE1"},{methodName:"getDefault",action:e,messages:"\u83B7\u53D6\u77ED\u4FE1\u4FE1\u606F-\u53D1\u9001\u77ED\u4FE1"},{methodName:"sendTextMessageWithSelfPermissions",action:e,messages:"\u83B7\u53D6\u77ED\u4FE1\u4FE1\u606F-\u53D1\u9001\u77ED\u4FE1"},{methodName:"sendMultipartTextMessageInternal",action:e,messages:"\u83B7\u53D6\u77ED\u4FE1\u4FE1\u606F-\u53D1\u9001\u77ED\u4FE1"},{methodName:"sendDataMessage",action:e,messages:"\u83B7\u53D6\u77ED\u4FE1\u4FE1\u606F-\u53D1\u9001\u77ED\u4FE1"},{methodName:"sendDataMessageWithSelfPermissions",action:e,messages:"\u83B7\u53D6\u77ED\u4FE1\u4FE1\u606F-\u53D1\u9001\u77ED\u4FE1"}],t)}function Mf(){var t="system",e="\u83B7\u53D6\u7CFB\u7EDF\u4FE1\u606F";U("android.provider.Settings$Secure",[{methodName:"getString",args:["android_id"],action:e,messages:"\u83B7\u53D6\u5B89\u5353ID"}],t),U("android.provider.Settings$System",[{methodName:"getString",args:["android_id"],action:e,messages:"\u83B7\u53D6\u5B89\u5353ID"}],t),U("android.os.Build",[{methodName:"getSerial",action:e,messages:"\u83B7\u53D6\u8BBE\u5907\u5E8F\u5217\u53F7"}],t),U("android.app.admin.DevicePolicyManager",[{methodName:"getWifiMacAddress",action:e,messages:"\u83B7\u53D6mac\u5730\u5740"}],t),U("android.content.ClipboardManager",[{methodName:"getPrimaryClip",action:e,messages:"\u8BFB\u53D6\u526A\u5207\u677F\u4FE1\u606F"},{methodName:"setPrimaryClip",action:e,messages:"\u5199\u5165\u526A\u5207\u677F\u4FE1\u606F"}],t),U("android.telephony.UiccCardInfo",[{methodName:"getIccId",action:e,messages:"\u8BFB\u53D6\u624B\u673AIccId\u4FE1\u606F"}],t),U("com.android.id.impl.IdProviderImpl",[{methodName:"getUDID",action:e,messages:"\u8BFB\u53D6\u5C0F\u7C73\u624B\u673AUDID"},{methodName:"getOAID",action:e,messages:"\u8BFB\u53D6\u5C0F\u7C73\u624B\u673AOAID"},{methodName:"getVAID",action:e,messages:"\u8BFB\u53D6\u5C0F\u7C73\u624B\u673AVAID"},{methodName:"getAAID",action:e,messages:"\u8BFB\u53D6\u5C0F\u7C73\u624B\u673AAAID"}],t),U("com.samsung.android.deviceidservice.IDeviceIdService$Stub$Proxy",[{methodName:"getOAID",action:e,messages:"\u8BFB\u53D6\u4E09\u661F\u624B\u673AOAID"},{methodName:"getVAID",action:e,messages:"\u8BFB\u53D6\u4E09\u661F\u624B\u673AVAID"},{methodName:"getAAID",action:e,messages:"\u8BFB\u53D6\u4E09\u661F\u624B\u673AAAID"}],t),U("repeackage.com.samsung.android.deviceidservice.IDeviceIdService$Stub$Proxy",[{methodName:"getOAID",action:e,messages:"\u8BFB\u53D6\u4E09\u661F\u624B\u673AOAID"},{methodName:"getVAID",action:e,messages:"\u8BFB\u53D6\u4E09\u661F\u624B\u673AVAID"},{methodName:"getAAID",action:e,messages:"\u8BFB\u53D6\u4E09\u661F\u624B\u673AAAID"}],t);var n="",r="",o="",s="";try{var i=Java.use("android.provider.ContactsContract");n=String(i.class.getDeclaredField("AUTHORITY").get("java.lang.Object"))}catch(u){console.log(u)}try{var c=Java.use("android.provider.CalendarContract");r=String(c.class.getDeclaredField("AUTHORITY").get("java.lang.Object"))}catch(u){console.log(u)}try{var a=Java.use("android.provider.BrowserContract");o=String(a.class.getDeclaredField("AUTHORITY").get("java.lang.Object"))}catch(u){console.log(u)}try{var l=Java.use("android.provider.MediaStore");s=String(l.class.getDeclaredField("AUTHORITY").get("java.lang.Object"))}catch(u){console.log(u)}try{for(var d=Java.use("android.content.ContentResolver"),f=d.query.overloads.length,p=0;p<f;p++)d.query.overloads[p].implementation=function(){if(!je[t]||fe>0)return this.query.apply(this,arguments);fe++;try{var u=this.query.apply(this,arguments),m="";try{m=arguments[0]?String(arguments[0]):""}catch{m=""}var h=arguments,_=function(){return Mt(h)};return n&&m.indexOf(n)!=-1?Be(t,e,"\u83B7\u53D6\u624B\u673A\u901A\u4FE1\u5F55\u5185\u5BB9",_):r&&m.indexOf(r)!=-1?Be(t,e,"\u83B7\u53D6\u65E5\u5386\u5185\u5BB9",_):o&&m.indexOf(o)!=-1?Be(t,e,"\u83B7\u53D6\u6D4F\u89C8\u5668\u5185\u5BB9",_):s&&m.indexOf(s)!=-1&&Be(t,e,"\u83B7\u53D6\u76F8\u518C\u5185\u5BB9",_),u}finally{fe--}}}catch(u){console.log(u)}}function kf(){var t="app",e="\u83B7\u53D6\u5176\u4ED6app\u4FE1\u606F";U("android.content.pm.PackageManager",[{methodName:"getInstalledPackages",action:e,messages:"APP\u83B7\u53D6\u4E86\u5176\u4ED6app\u4FE1\u606F"},{methodName:"getInstalledApplications",action:e,messages:"APP\u83B7\u53D6\u4E86\u5176\u4ED6app\u4FE1\u606F"}],t),U("android.app.ApplicationPackageManager",[{methodName:"getInstalledPackages",action:e,messages:"APP\u83B7\u53D6\u4E86\u5176\u4ED6app\u4FE1\u606F"},{methodName:"getInstalledApplications",action:e,messages:"APP\u83B7\u53D6\u4E86\u5176\u4ED6app\u4FE1\u606F"},{methodName:"queryIntentActivities",action:e,messages:"APP\u83B7\u53D6\u4E86\u5176\u4ED6app\u4FE1\u606F"}],t),U("android.app.ActivityManager",[{methodName:"getRunningAppProcesses",action:e,messages:"\u83B7\u53D6\u4E86\u6B63\u5728\u8FD0\u884C\u7684App"},{methodName:"getRunningServiceControlPanel",action:e,messages:"\u83B7\u53D6\u4E86\u6B63\u5728\u8FD0\u884C\u7684\u670D\u52A1\u9762\u677F"}],t),Gr("getApplicationInfo",e,t),Gr("getPackageInfoAsUser",e,t),Gr("getInstallerPackageName",e,t)}function xf(){var t="location",e="\u83B7\u53D6\u4F4D\u7F6E\u4FE1\u606F";U("android.location.LocationManager",[{methodName:"requestLocationUpdates",action:e,messages:e},{methodName:"getLastKnownLocation",action:e,messages:e},{methodName:"getBestProvider",action:e,messages:e},{methodName:"getGnssHardwareModelName",action:e,messages:e},{methodName:"getGnssYearOfHardware",action:e,messages:e},{methodName:"getProvider",action:e,messages:e},{methodName:"requestSingleUpdate",action:e,messages:e},{methodName:"getCurrentLocation",action:e,messages:e}],t),U("android.location.Location",[{methodName:"getAccuracy",action:e,messages:e},{methodName:"getAltitude",action:e,messages:e},{methodName:"getBearing",action:e,messages:e},{methodName:"getBearingAccuracyDegrees",action:e,messages:e},{methodName:"getElapsedRealtimeNanos",action:e,messages:e},{methodName:"getExtras",action:e,messages:e},{methodName:"getLatitude",action:e,messages:e},{methodName:"getLongitude",action:e,messages:e},{methodName:"getProvider",action:e,messages:e},{methodName:"getSpeed",action:e,messages:e},{methodName:"getSpeedAccuracyMetersPerSecond",action:e,messages:e},{methodName:"getTime",action:e,messages:e},{methodName:"getVerticalAccuracyMeters",action:e,messages:e}],t),U("android.location.Geocoder",[{methodName:"getFromLocation",action:e,messages:e},{methodName:"getFromLocationName",action:e,messages:e}],t)}function Of(){var t="camera",e="\u8C03\u7528\u6444\u50CF\u5934";U("android.hardware.Camera",[{methodName:"open",action:e,messages:e}],t),U("android.hardware.camera2.CameraManager",[{methodName:"openCamera",action:e,messages:e}],t),U("androidx.camera.core.ImageCapture",[{methodName:"takePicture",action:e,messages:"\u8C03\u7528\u6444\u50CF\u5934\u62CD\u7167"}],t)}function Pf(){var t="network",e="\u83B7\u53D6\u7F51\u7EDC\u4FE1\u606F";U("android.net.wifi.WifiInfo",[{methodName:"getMacAddress",action:e,messages:"\u83B7\u53D6Mac\u5730\u5740"},{methodName:"getSSID",action:e,messages:"\u83B7\u53D6wifi SSID"},{methodName:"getBSSID",action:e,messages:"\u83B7\u53D6wifi BSSID"}],t),U("android.net.wifi.WifiManager",[{methodName:"getConnectionInfo",action:e,messages:"\u83B7\u53D6wifi\u4FE1\u606F"},{methodName:"getConfiguredNetworks",action:e,messages:"\u83B7\u53D6wifi\u4FE1\u606F"},{methodName:"getScanResults",action:e,messages:"\u83B7\u53D6wifi\u4FE1\u606F"},{methodName:"getWifiState",action:e,messages:"\u83B7\u53D6wifi\u72B6\u6001\u4FE1\u606F"}],t),U("java.net.InetAddress",[{methodName:"getHostAddress",action:e,messages:"\u83B7\u53D6IP\u5730\u5740"},{methodName:"getAddress",action:e,messages:"\u83B7\u53D6\u7F51\u7EDCaddress\u4FE1\u606F"},{methodName:"getHostName",action:e,messages:"\u83B7\u53D6\u7F51\u7EDChostname\u4FE1\u606F"}],t),U("java.net.Inet4Address",[{methodName:"getHostAddress",action:e,messages:"\u83B7\u53D6IP\u5730\u5740"}],t),U("java.net.Inet6Address",[{methodName:"getHostAddress",action:e,messages:"\u83B7\u53D6IP\u5730\u5740"}],t),U("java.net.NetworkInterface",[{methodName:"getHardwareAddress",action:e,messages:"\u83B7\u53D6Mac\u5730\u5740"}],t),U("android.net.NetworkInfo",[{methodName:"getType",action:e,messages:"\u83B7\u53D6\u7F51\u7EDC\u7C7B\u578B"},{methodName:"getTypeName",action:e,messages:"\u83B7\u53D6\u7F51\u7EDC\u7C7B\u578B\u540D\u79F0"},{methodName:"getExtraInfo",action:e,messages:"\u83B7\u53D6\u7F51\u7EDC\u540D\u79F0"},{methodName:"isAvailable",action:e,messages:"\u83B7\u53D6\u7F51\u7EDC\u662F\u5426\u53EF\u7528"},{methodName:"isConnected",action:e,messages:"\u83B7\u53D6\u7F51\u7EDC\u662F\u5426\u8FDE\u63A5"}],t),U("android.net.ConnectivityManager",[{methodName:"getActiveNetworkInfo",action:e,messages:"\u83B7\u53D6\u7F51\u7EDC\u72B6\u6001\u4FE1\u606F"}],t),U("java.net.InetSocketAddress",[{methodName:"getHostAddress",action:e,messages:"\u83B7\u53D6\u7F51\u7EDChostaddress\u4FE1\u606F"},{methodName:"getAddress",action:e,messages:"\u83B7\u53D6\u7F51\u7EDCaddress\u4FE1\u606F"},{methodName:"getHostName",action:e,messages:"\u83B7\u53D6\u7F51\u7EDChostname\u4FE1\u606F"}],t);try{var n=Java.use("android.net.wifi.WifiInfo");n.getIpAddress.implementation=function(){if(!je[t]||fe>0)return this.getIpAddress.apply(this,arguments);fe++;try{var r=this.getIpAddress.apply(this,arguments),o=new Array;o[0]=r>>>24>>>0,o[1]=r<<8>>>24>>>0,o[2]=r<<16>>>24,o[3]=r<<24>>>24;var s=String(o[3])+"."+String(o[2])+"."+String(o[1])+"."+String(o[0]);return Be(t,e,"\u83B7\u53D6IP\u5730\u5740\uFF1A"+s,Mt(arguments)),r}finally{fe--}}}catch(r){console.log(r)}}function jf(){var t="bluetooth",e="\u83B7\u53D6\u84DD\u7259\u8BBE\u5907\u4FE1\u606F";U("android.bluetooth.BluetoothDevice",[{methodName:"getName",action:e,messages:"\u83B7\u53D6\u84DD\u7259\u8BBE\u5907\u540D\u79F0"},{methodName:"getAddress",action:e,messages:"\u83B7\u53D6\u84DD\u7259\u8BBE\u5907mac"}],t),U("android.bluetooth.BluetoothAdapter",[{methodName:"getName",action:e,messages:"\u83B7\u53D6\u84DD\u7259\u8BBE\u5907\u540D\u79F0"}],t)}function Rf(){var t="file",e="\u6587\u4EF6\u64CD\u4F5C";U("java.io.RandomAccessFile",[{methodName:"$init",action:e,messages:"RandomAccessFile\u5199\u6587\u4EF6"}],t),U("java.io.File",[{methodName:"mkdirs",action:e,messages:"\u5C1D\u8BD5\u5199\u5165sdcard\u521B\u5EFA\u5C0F\u7C73\u5E02\u573A\u5BA1\u6838\u53EF\u80FD\u4E0D\u901A\u8FC7"},{methodName:"mkdir",action:e,messages:"\u5C1D\u8BD5\u5199\u5165sdcard\u521B\u5EFA\u5C0F\u7C73\u5E02\u573A\u5BA1\u6838\u53EF\u80FD\u4E0D\u901A\u8FC7"}],t)}function Ff(){var t="media",e="\u83B7\u53D6\u9EA6\u514B\u98CE";U("android.media.MediaRecorder",[{methodName:"start",action:e,messages:"\u83B7\u53D6\u9EA6\u514B\u98CE"}],t),U("android.media.AudioRecord",[{methodName:"startRecording",action:e,messages:"\u83B7\u53D6\u9EA6\u514B\u98CE"}],t)}function Df(){var t="sensor",e="\u83B7\u53D6\u4F20\u611F\u5668\u4FE1\u606F";U("android.hardware.SensorManager",[{methodName:"getSensorList",action:e,messages:"\u83B7\u53D6\u4F20\u611F\u5668\u4FE1\u606F"}],t)}function qs(t){if(!t||!t.class_name||!t.method_name)return!1;var e=String(t.class_name),n=String(t.method_name);n==="<init>"&&(n="$init");var r=Array.isArray(t.args)?t.args:[],o="[]";try{o=JSON.stringify(r)}catch{o="[]"}var s=e+"#"+n+"#"+o;if(Js[s])return!0;var i=t.action||"\u7528\u6237\u81EA\u5B9A\u4E49hook",c=t.messages||t.action||"",a=Hr(e,n,r,i,c,"custom");return a?Js[s]=!0:console.log("[camille] custom hook install failed: "+s),a}function Uf(){for(var t="custom",e="\u7528\u6237\u81EA\u5B9A\u4E49hook",n=0;n<dn.length;n++)try{qs(dn[n])}catch(r){console.log("[camille] installOneCustomRule err: "+r)}}function Bf(){for(var t={permission:[Tf],phone:[Lf],system:[Mf],app:[kf],location:[xf],network:[Pf],camera:[Of],bluetooth:[jf],file:[Rf],media:[Ff],sensor:[Df],custom:[Uf]},e=[],n=0;n<Qe.length;n++){var r=Qe[n];Lt=r;try{for(var o=t[r],s=0;s<o.length;s++)o[s]();e.push(r)}catch(i){console.log("[camille] module "+r+" install error: "+i),ze({type:"module_error",module:r,error:String(i)})}finally{Lt=""}}return e}function zf(t){var e="all",n=[];t&&typeof t=="object"&&(e=t.type||"all",Array.isArray(t.data)?n=t.data:typeof t.data=="string"&&t.data.length>0&&(n=t.data.split(",")));for(var r=0;r<n.length;r++)Qe.indexOf(n[r])===-1&&ze({type:"noFoundModule",data:n[r]});for(var o={},s=0;s<Qe.length;s++){var i=Qe[s];e==="use"?o[i]=n.indexOf(i)!==-1:e==="nouse"?o[i]=n.indexOf(i)===-1:o[i]=!0}return o}function Vf(t){if(t&&(t.type==="message"&&t.payload&&typeof t.payload=="object"&&(t=t.payload),typeof t=="object")){if(t.type==="init"){if(Vs)return;if(Vs=!0,$r=t.pkg_name||"",je=zf(t.modules),Array.isArray(t.custom_hooks))for(var e=0;e<t.custom_hooks.length;e++)dn.push(t.custom_hooks[e]);if(t.bypass_tracerpid===!0&&!Gs)try{Nf(),Gs=!0}catch(o){console.log("[camille] ByPassTracerPid err: "+o)}Java.perform(function(){var o=[];try{o=Bf()}catch(i){console.log("[camille] useModule err: "+i)}var s="";try{s=String(Java.androidVersion)}catch{s=""}ze({type:"loaded",modules:o,android_version:s})})}else if(t.type==="set_module"){var n=t.name;n&&(je[n]=!!t.enable,ze({type:"module_switched",name:n,enable:!!t.enable}))}else if(t.type==="custom_add"){var r=t.rule;r&&r.class_name&&r.method_name&&(dn.push(r),Java.perform(function(){try{qs(r)}catch(o){console.log("[camille] custom_add err: "+o),ze({type:"module_error",module:"custom",error:String(o)})}}))}}}function Ws(){recv(function(t){try{Vf(t)}catch(e){console.log("[camille] handle msg err: "+e)}Ws()})}Ws();ze({type:"ready"})});var Yt={};si(Yt,{ArtMethod:()=>Gt,ArtStackVisitor:()=>Jn,DVM_JNI_ENV_OFFSET_SELF:()=>_o,HandleVector:()=>yt,VariableSizedHandleScope:()=>bt,backtrace:()=>or,deoptimizeBootImage:()=>lr,deoptimizeEverything:()=>cr,deoptimizeMethod:()=>ar,ensureClassInitialized:()=>Mc,getAndroidApiLevel:()=>te,getAndroidVersion:()=>vt,getApi:()=>G,getArtApexVersion:()=>Qn,getArtClassSpec:()=>Xn,getArtFieldSpec:()=>Kt,getArtMethodSpec:()=>ge,getArtThreadFromEnv:()=>Qt,getArtThreadSpec:()=>tt,makeArtClassLoaderVisitor:()=>rr,makeArtClassVisitor:()=>nr,makeMethodMangler:()=>wl,makeObjectVisitorPredicate:()=>ur,revertGlobalPatches:()=>sr,translateMethod:()=>Il,withAllArtThreadsSuspended:()=>tr,withRunnableArtThread:()=>ve});var{pageSize:un,pointerSize:ci}=Process,fn=class{constructor(e){this.sliceSize=e,this.slicesPerPage=un/e,this.pages=[],this.free=[]}allocateSlice(e,n){let r=e.near===void 0,o=n===1;if(r&&o){let s=this.free.pop();if(s!==void 0)return s}else if(n<un){let{free:s}=this,i=s.length,c=o?null:ptr(n-1);for(let a=0;a!==i;a++){let l=s[a],d=r||this._isSliceNear(l,e),f=o||l.and(c).isNull();if(d&&f)return s.splice(a,1)[0]}}return this._allocatePage(e)}_allocatePage(e){let n=Memory.alloc(un,e),{sliceSize:r,slicesPerPage:o}=this;for(let s=1;s!==o;s++){let i=n.add(s*r);this.free.push(i)}return this.pages.push(n),n}_isSliceNear(e,n){let r=e.add(this.sliceSize),{near:o,maxDistance:s}=n,i=qr(o.sub(e)),c=qr(o.sub(r));return i.compare(s)<=0&&c.compare(s)<=0}freeSlice(e){this.free.push(e)}};function qr(t){let e=ci===4?31:63,n=ptr(1).shl(e).not();return t.and(n)}function pn(t){return new fn(t)}function de(t,e){if(e!==0)throw new Error(t+" failed: "+e)}var Pt={v1_0:805371904,v1_2:805372416},jt={canTagObjects:1},{pointerSize:li}=Process,di={exceptions:"propagate"};function ke(t,e){this.handle=t,this.vm=e,this.vtable=t.readPointer()}ke.prototype.deallocate=ft(47,"int32",["pointer","pointer"],function(t,e){return t(this.handle,e)});ke.prototype.getLoadedClasses=ft(78,"int32",["pointer","pointer","pointer"],function(t,e,n){let r=t(this.handle,e,n);de("EnvJvmti::getLoadedClasses",r)});ke.prototype.iterateOverInstancesOfClass=ft(112,"int32",["pointer","pointer","int","pointer","pointer"],function(t,e,n,r,o){let s=t(this.handle,e,n,r,o);de("EnvJvmti::iterateOverInstancesOfClass",s)});ke.prototype.getObjectsWithTags=ft(114,"int32",["pointer","int","pointer","pointer","pointer","pointer"],function(t,e,n,r,o,s){let i=t(this.handle,e,n,r,o,s);de("EnvJvmti::getObjectsWithTags",i)});ke.prototype.addCapabilities=ft(142,"int32",["pointer","pointer"],function(t,e){return t(this.handle,e)});function ft(t,e,n,r){let o=null;return function(){o===null&&(o=new NativeFunction(this.vtable.add((t-1)*li).readPointer(),e,n,di));let s=[o];return s=s.concat.apply(s,arguments),r.apply(this,s)}}function xe(t,e,{limit:n}){let r=t,o=null;for(let s=0;s!==n;s++){let i=Instruction.parse(r),c=e(i,o);if(c!==null)return c;r=i.next,o=i}return null}function le(t){let e=null,n=!1;return function(...r){return n||(e=t(...r),n=!0),e}}function b(t,e){this.handle=t,this.vm=e}var Rt=Process.pointerSize,Fe=2,ui=28,fi=34,pi=37,hi=40,mi=43,_i=46,gi=49,yi=52,bi=55,vi=58,Ei=61,Si=64,wi=67,Ii=70,Ai=73,Ni=76,Ci=79,Ti=82,Li=85,Mi=88,ki=91,xi=114,Oi=117,Pi=120,ji=123,Ri=126,Fi=129,Di=132,Ui=135,Bi=138,zi=141,Vi=95,Ji=96,Gi=97,$i=98,Hi=99,Zi=100,qi=101,Wi=102,Ki=103,Qi=104,Yi=105,Xi=106,ea=107,ta=108,na=109,ra=110,oa=111,sa=112,ia=145,aa=146,ca=147,la=148,da=149,ua=150,fa=151,pa=152,ha=153,ma=154,_a=155,ga=156,ya=157,ba=158,va=159,Ea=160,Sa=161,wa=162,Ia={pointer:fi,uint8:pi,int8:hi,uint16:mi,int16:_i,int32:gi,int64:yi,float:bi,double:vi,void:Ei},Aa={pointer:Si,uint8:wi,int8:Ii,uint16:Ai,int16:Ni,int32:Ci,int64:Ti,float:Li,double:Mi,void:ki},Na={pointer:xi,uint8:Oi,int8:Pi,uint16:ji,int16:Ri,int32:Fi,int64:Di,float:Ui,double:Bi,void:zi},Ca={pointer:Vi,uint8:Ji,int8:Gi,uint16:$i,int16:Hi,int32:Zi,int64:qi,float:Wi,double:Ki},Ta={pointer:Qi,uint8:Yi,int8:Xi,uint16:ea,int16:ta,int32:na,int64:ra,float:oa,double:sa},La={pointer:ia,uint8:aa,int8:ca,uint16:la,int16:da,int32:ua,int64:fa,float:pa,double:ha},Ma={pointer:ma,uint8:_a,int8:ga,uint16:ya,int16:ba,int32:va,int64:Ea,float:Sa,double:wa},Kr={exceptions:"propagate"},hn=null,An=[];b.dispose=function(t){An.forEach(t.deleteGlobalRef,t),An=[]};function Je(t){return An.push(t),t}function Ft(t){return hn===null&&(hn=t.handle.readPointer()),hn}function L(t,e,n,r){let o=null;return function(){o===null&&(o=new NativeFunction(Ft(this).add(t*Rt).readPointer(),e,n,Kr));let s=[o];return s=s.concat.apply(s,arguments),r.apply(this,s)}}b.prototype.getVersion=L(4,"int32",["pointer"],function(t){return t(this.handle)});b.prototype.findClass=L(6,"pointer",["pointer","pointer"],function(t,e){let n=t(this.handle,Memory.allocUtf8String(e));return this.throwIfExceptionPending(),n});b.prototype.throwIfExceptionPending=function(){let t=this.exceptionOccurred();if(t.isNull())return;this.exceptionClear();let e=this.newGlobalRef(t);this.deleteLocalRef(t);let n=this.vaMethod("pointer",[])(this.handle,e,this.javaLangObject().toString),r=this.stringFromJni(n);this.deleteLocalRef(n);let o=new Error(r);throw o.$h=e,Script.bindWeak(o,ka(this.vm,e)),o};function ka(t,e){return function(){t.perform(n=>{n.deleteGlobalRef(e)})}}b.prototype.fromReflectedMethod=L(7,"pointer",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.fromReflectedField=L(8,"pointer",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.toReflectedMethod=L(9,"pointer",["pointer","pointer","pointer","uint8"],function(t,e,n,r){return t(this.handle,e,n,r)});b.prototype.getSuperclass=L(10,"pointer",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.isAssignableFrom=L(11,"uint8",["pointer","pointer","pointer"],function(t,e,n){return!!t(this.handle,e,n)});b.prototype.toReflectedField=L(12,"pointer",["pointer","pointer","pointer","uint8"],function(t,e,n,r){return t(this.handle,e,n,r)});b.prototype.throw=L(13,"int32",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.exceptionOccurred=L(15,"pointer",["pointer"],function(t){return t(this.handle)});b.prototype.exceptionDescribe=L(16,"void",["pointer"],function(t){t(this.handle)});b.prototype.exceptionClear=L(17,"void",["pointer"],function(t){t(this.handle)});b.prototype.pushLocalFrame=L(19,"int32",["pointer","int32"],function(t,e){return t(this.handle,e)});b.prototype.popLocalFrame=L(20,"pointer",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.newGlobalRef=L(21,"pointer",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.deleteGlobalRef=L(22,"void",["pointer","pointer"],function(t,e){t(this.handle,e)});b.prototype.deleteLocalRef=L(23,"void",["pointer","pointer"],function(t,e){t(this.handle,e)});b.prototype.isSameObject=L(24,"uint8",["pointer","pointer","pointer"],function(t,e,n){return!!t(this.handle,e,n)});b.prototype.newLocalRef=L(25,"pointer",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.allocObject=L(27,"pointer",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.getObjectClass=L(31,"pointer",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.isInstanceOf=L(32,"uint8",["pointer","pointer","pointer"],function(t,e,n){return!!t(this.handle,e,n)});b.prototype.getMethodId=L(33,"pointer",["pointer","pointer","pointer","pointer"],function(t,e,n,r){return t(this.handle,e,Memory.allocUtf8String(n),Memory.allocUtf8String(r))});b.prototype.getFieldId=L(94,"pointer",["pointer","pointer","pointer","pointer"],function(t,e,n,r){return t(this.handle,e,Memory.allocUtf8String(n),Memory.allocUtf8String(r))});b.prototype.getIntField=L(100,"int32",["pointer","pointer","pointer"],function(t,e,n){return t(this.handle,e,n)});b.prototype.getStaticMethodId=L(113,"pointer",["pointer","pointer","pointer","pointer"],function(t,e,n,r){return t(this.handle,e,Memory.allocUtf8String(n),Memory.allocUtf8String(r))});b.prototype.getStaticFieldId=L(144,"pointer",["pointer","pointer","pointer","pointer"],function(t,e,n,r){return t(this.handle,e,Memory.allocUtf8String(n),Memory.allocUtf8String(r))});b.prototype.getStaticIntField=L(150,"int32",["pointer","pointer","pointer"],function(t,e,n){return t(this.handle,e,n)});b.prototype.getStringLength=L(164,"int32",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.getStringChars=L(165,"pointer",["pointer","pointer","pointer"],function(t,e){return t(this.handle,e,NULL)});b.prototype.releaseStringChars=L(166,"void",["pointer","pointer","pointer"],function(t,e,n){t(this.handle,e,n)});b.prototype.newStringUtf=L(167,"pointer",["pointer","pointer"],function(t,e){let n=Memory.allocUtf8String(e);return t(this.handle,n)});b.prototype.getStringUtfChars=L(169,"pointer",["pointer","pointer","pointer"],function(t,e){return t(this.handle,e,NULL)});b.prototype.releaseStringUtfChars=L(170,"void",["pointer","pointer","pointer"],function(t,e,n){t(this.handle,e,n)});b.prototype.getArrayLength=L(171,"int32",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.newObjectArray=L(172,"pointer",["pointer","int32","pointer","pointer"],function(t,e,n,r){return t(this.handle,e,n,r)});b.prototype.getObjectArrayElement=L(173,"pointer",["pointer","pointer","int32"],function(t,e,n){return t(this.handle,e,n)});b.prototype.setObjectArrayElement=L(174,"void",["pointer","pointer","int32","pointer"],function(t,e,n,r){t(this.handle,e,n,r)});b.prototype.newBooleanArray=L(175,"pointer",["pointer","int32"],function(t,e){return t(this.handle,e)});b.prototype.newByteArray=L(176,"pointer",["pointer","int32"],function(t,e){return t(this.handle,e)});b.prototype.newCharArray=L(177,"pointer",["pointer","int32"],function(t,e){return t(this.handle,e)});b.prototype.newShortArray=L(178,"pointer",["pointer","int32"],function(t,e){return t(this.handle,e)});b.prototype.newIntArray=L(179,"pointer",["pointer","int32"],function(t,e){return t(this.handle,e)});b.prototype.newLongArray=L(180,"pointer",["pointer","int32"],function(t,e){return t(this.handle,e)});b.prototype.newFloatArray=L(181,"pointer",["pointer","int32"],function(t,e){return t(this.handle,e)});b.prototype.newDoubleArray=L(182,"pointer",["pointer","int32"],function(t,e){return t(this.handle,e)});b.prototype.getBooleanArrayElements=L(183,"pointer",["pointer","pointer","pointer"],function(t,e){return t(this.handle,e,NULL)});b.prototype.getByteArrayElements=L(184,"pointer",["pointer","pointer","pointer"],function(t,e){return t(this.handle,e,NULL)});b.prototype.getCharArrayElements=L(185,"pointer",["pointer","pointer","pointer"],function(t,e){return t(this.handle,e,NULL)});b.prototype.getShortArrayElements=L(186,"pointer",["pointer","pointer","pointer"],function(t,e){return t(this.handle,e,NULL)});b.prototype.getIntArrayElements=L(187,"pointer",["pointer","pointer","pointer"],function(t,e){return t(this.handle,e,NULL)});b.prototype.getLongArrayElements=L(188,"pointer",["pointer","pointer","pointer"],function(t,e){return t(this.handle,e,NULL)});b.prototype.getFloatArrayElements=L(189,"pointer",["pointer","pointer","pointer"],function(t,e){return t(this.handle,e,NULL)});b.prototype.getDoubleArrayElements=L(190,"pointer",["pointer","pointer","pointer"],function(t,e){return t(this.handle,e,NULL)});b.prototype.releaseBooleanArrayElements=L(191,"pointer",["pointer","pointer","pointer","int32"],function(t,e,n){t(this.handle,e,n,Fe)});b.prototype.releaseByteArrayElements=L(192,"pointer",["pointer","pointer","pointer","int32"],function(t,e,n){t(this.handle,e,n,Fe)});b.prototype.releaseCharArrayElements=L(193,"pointer",["pointer","pointer","pointer","int32"],function(t,e,n){t(this.handle,e,n,Fe)});b.prototype.releaseShortArrayElements=L(194,"pointer",["pointer","pointer","pointer","int32"],function(t,e,n){t(this.handle,e,n,Fe)});b.prototype.releaseIntArrayElements=L(195,"pointer",["pointer","pointer","pointer","int32"],function(t,e,n){t(this.handle,e,n,Fe)});b.prototype.releaseLongArrayElements=L(196,"pointer",["pointer","pointer","pointer","int32"],function(t,e,n){t(this.handle,e,n,Fe)});b.prototype.releaseFloatArrayElements=L(197,"pointer",["pointer","pointer","pointer","int32"],function(t,e,n){t(this.handle,e,n,Fe)});b.prototype.releaseDoubleArrayElements=L(198,"pointer",["pointer","pointer","pointer","int32"],function(t,e,n){t(this.handle,e,n,Fe)});b.prototype.getByteArrayRegion=L(200,"void",["pointer","pointer","int","int","pointer"],function(t,e,n,r,o){t(this.handle,e,n,r,o)});b.prototype.setBooleanArrayRegion=L(207,"void",["pointer","pointer","int32","int32","pointer"],function(t,e,n,r,o){t(this.handle,e,n,r,o)});b.prototype.setByteArrayRegion=L(208,"void",["pointer","pointer","int32","int32","pointer"],function(t,e,n,r,o){t(this.handle,e,n,r,o)});b.prototype.setCharArrayRegion=L(209,"void",["pointer","pointer","int32","int32","pointer"],function(t,e,n,r,o){t(this.handle,e,n,r,o)});b.prototype.setShortArrayRegion=L(210,"void",["pointer","pointer","int32","int32","pointer"],function(t,e,n,r,o){t(this.handle,e,n,r,o)});b.prototype.setIntArrayRegion=L(211,"void",["pointer","pointer","int32","int32","pointer"],function(t,e,n,r,o){t(this.handle,e,n,r,o)});b.prototype.setLongArrayRegion=L(212,"void",["pointer","pointer","int32","int32","pointer"],function(t,e,n,r,o){t(this.handle,e,n,r,o)});b.prototype.setFloatArrayRegion=L(213,"void",["pointer","pointer","int32","int32","pointer"],function(t,e,n,r,o){t(this.handle,e,n,r,o)});b.prototype.setDoubleArrayRegion=L(214,"void",["pointer","pointer","int32","int32","pointer"],function(t,e,n,r,o){t(this.handle,e,n,r,o)});b.prototype.registerNatives=L(215,"int32",["pointer","pointer","pointer","int32"],function(t,e,n,r){return t(this.handle,e,n,r)});b.prototype.monitorEnter=L(217,"int32",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.monitorExit=L(218,"int32",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.getDirectBufferAddress=L(230,"pointer",["pointer","pointer"],function(t,e){return t(this.handle,e)});b.prototype.getObjectRefType=L(232,"int32",["pointer","pointer"],function(t,e){return t(this.handle,e)});var Wr=new Map;function Dt(t,e,n,r){return Cn(this,"p",Oa,t,e,n,r)}function Nn(t,e,n,r){return Cn(this,"v",Pa,t,e,n,r)}function xa(t,e,n,r){return Cn(this,"n",ja,t,e,n,r)}function Cn(t,e,n,r,o,s,i){if(i!==void 0)return n(t,r,o,s,i);let c=[r,e,o].concat(s).join("|"),a=Wr.get(c);return a===void 0&&(a=n(t,r,o,s,Kr),Wr.set(c,a)),a}function Oa(t,e,n,r,o){return new NativeFunction(Ft(t).add(e*Rt).readPointer(),n,["pointer","pointer","pointer"].concat(r),o)}function Pa(t,e,n,r,o){return new NativeFunction(Ft(t).add(e*Rt).readPointer(),n,["pointer","pointer","pointer","..."].concat(r),o)}function ja(t,e,n,r,o){return new NativeFunction(Ft(t).add(e*Rt).readPointer(),n,["pointer","pointer","pointer","pointer","..."].concat(r),o)}b.prototype.constructor=function(t,e){return Nn.call(this,ui,"pointer",t,e)};b.prototype.vaMethod=function(t,e,n){let r=Ia[t];if(r===void 0)throw new Error("Unsupported type: "+t);return Nn.call(this,r,t,e,n)};b.prototype.nonvirtualVaMethod=function(t,e,n){let r=Aa[t];if(r===void 0)throw new Error("Unsupported type: "+t);return xa.call(this,r,t,e,n)};b.prototype.staticVaMethod=function(t,e,n){let r=Na[t];if(r===void 0)throw new Error("Unsupported type: "+t);return Nn.call(this,r,t,e,n)};b.prototype.getField=function(t){let e=Ca[t];if(e===void 0)throw new Error("Unsupported type: "+t);return Dt.call(this,e,t,[])};b.prototype.getStaticField=function(t){let e=La[t];if(e===void 0)throw new Error("Unsupported type: "+t);return Dt.call(this,e,t,[])};b.prototype.setField=function(t){let e=Ta[t];if(e===void 0)throw new Error("Unsupported type: "+t);return Dt.call(this,e,"void",[t])};b.prototype.setStaticField=function(t){let e=Ma[t];if(e===void 0)throw new Error("Unsupported type: "+t);return Dt.call(this,e,"void",[t])};var mn=null;b.prototype.javaLangClass=function(){if(mn===null){let t=this.findClass("java/lang/Class");try{let e=this.getMethodId.bind(this,t);mn={handle:Je(this.newGlobalRef(t)),getName:e("getName","()Ljava/lang/String;"),getSimpleName:e("getSimpleName","()Ljava/lang/String;"),getGenericSuperclass:e("getGenericSuperclass","()Ljava/lang/reflect/Type;"),getDeclaredConstructors:e("getDeclaredConstructors","()[Ljava/lang/reflect/Constructor;"),getDeclaredMethods:e("getDeclaredMethods","()[Ljava/lang/reflect/Method;"),getDeclaredFields:e("getDeclaredFields","()[Ljava/lang/reflect/Field;"),isArray:e("isArray","()Z"),isPrimitive:e("isPrimitive","()Z"),isInterface:e("isInterface","()Z"),getComponentType:e("getComponentType","()Ljava/lang/Class;")}}finally{this.deleteLocalRef(t)}}return mn};var _n=null;b.prototype.javaLangObject=function(){if(_n===null){let t=this.findClass("java/lang/Object");try{let e=this.getMethodId.bind(this,t);_n={handle:Je(this.newGlobalRef(t)),toString:e("toString","()Ljava/lang/String;"),getClass:e("getClass","()Ljava/lang/Class;")}}finally{this.deleteLocalRef(t)}}return _n};var gn=null;b.prototype.javaLangReflectConstructor=function(){if(gn===null){let t=this.findClass("java/lang/reflect/Constructor");try{gn={getGenericParameterTypes:this.getMethodId(t,"getGenericParameterTypes","()[Ljava/lang/reflect/Type;")}}finally{this.deleteLocalRef(t)}}return gn};var yn=null;b.prototype.javaLangReflectMethod=function(){if(yn===null){let t=this.findClass("java/lang/reflect/Method");try{let e=this.getMethodId.bind(this,t);yn={getName:e("getName","()Ljava/lang/String;"),getGenericParameterTypes:e("getGenericParameterTypes","()[Ljava/lang/reflect/Type;"),getParameterTypes:e("getParameterTypes","()[Ljava/lang/Class;"),getGenericReturnType:e("getGenericReturnType","()Ljava/lang/reflect/Type;"),getGenericExceptionTypes:e("getGenericExceptionTypes","()[Ljava/lang/reflect/Type;"),getModifiers:e("getModifiers","()I"),isVarArgs:e("isVarArgs","()Z")}}finally{this.deleteLocalRef(t)}}return yn};var bn=null;b.prototype.javaLangReflectField=function(){if(bn===null){let t=this.findClass("java/lang/reflect/Field");try{let e=this.getMethodId.bind(this,t);bn={getName:e("getName","()Ljava/lang/String;"),getType:e("getType","()Ljava/lang/Class;"),getGenericType:e("getGenericType","()Ljava/lang/reflect/Type;"),getModifiers:e("getModifiers","()I"),toString:e("toString","()Ljava/lang/String;")}}finally{this.deleteLocalRef(t)}}return bn};var vn=null;b.prototype.javaLangReflectTypeVariable=function(){if(vn===null){let t=this.findClass("java/lang/reflect/TypeVariable");try{let e=this.getMethodId.bind(this,t);vn={handle:Je(this.newGlobalRef(t)),getName:e("getName","()Ljava/lang/String;"),getBounds:e("getBounds","()[Ljava/lang/reflect/Type;"),getGenericDeclaration:e("getGenericDeclaration","()Ljava/lang/reflect/GenericDeclaration;")}}finally{this.deleteLocalRef(t)}}return vn};var En=null;b.prototype.javaLangReflectWildcardType=function(){if(En===null){let t=this.findClass("java/lang/reflect/WildcardType");try{let e=this.getMethodId.bind(this,t);En={handle:Je(this.newGlobalRef(t)),getLowerBounds:e("getLowerBounds","()[Ljava/lang/reflect/Type;"),getUpperBounds:e("getUpperBounds","()[Ljava/lang/reflect/Type;")}}finally{this.deleteLocalRef(t)}}return En};var Sn=null;b.prototype.javaLangReflectGenericArrayType=function(){if(Sn===null){let t=this.findClass("java/lang/reflect/GenericArrayType");try{Sn={handle:Je(this.newGlobalRef(t)),getGenericComponentType:this.getMethodId(t,"getGenericComponentType","()Ljava/lang/reflect/Type;")}}finally{this.deleteLocalRef(t)}}return Sn};var wn=null;b.prototype.javaLangReflectParameterizedType=function(){if(wn===null){let t=this.findClass("java/lang/reflect/ParameterizedType");try{let e=this.getMethodId.bind(this,t);wn={handle:Je(this.newGlobalRef(t)),getActualTypeArguments:e("getActualTypeArguments","()[Ljava/lang/reflect/Type;"),getRawType:e("getRawType","()Ljava/lang/reflect/Type;"),getOwnerType:e("getOwnerType","()Ljava/lang/reflect/Type;")}}finally{this.deleteLocalRef(t)}}return wn};var In=null;b.prototype.javaLangString=function(){if(In===null){let t=this.findClass("java/lang/String");try{In={handle:Je(this.newGlobalRef(t))}}finally{this.deleteLocalRef(t)}}return In};b.prototype.getClassName=function(t){let e=this.vaMethod("pointer",[])(this.handle,t,this.javaLangClass().getName);try{return this.stringFromJni(e)}finally{this.deleteLocalRef(e)}};b.prototype.getObjectClassName=function(t){let e=this.getObjectClass(t);try{return this.getClassName(e)}finally{this.deleteLocalRef(e)}};b.prototype.getActualTypeArgument=function(t){let e=this.vaMethod("pointer",[])(this.handle,t,this.javaLangReflectParameterizedType().getActualTypeArguments);if(this.throwIfExceptionPending(),!e.isNull())try{return this.getTypeNameFromFirstTypeElement(e)}finally{this.deleteLocalRef(e)}};b.prototype.getTypeNameFromFirstTypeElement=function(t){if(this.getArrayLength(t)>0){let n=this.getObjectArrayElement(t,0);try{return this.getTypeName(n)}finally{this.deleteLocalRef(n)}}else return"java.lang.Object"};b.prototype.getTypeName=function(t,e){let n=this.vaMethod("pointer",[]);if(this.isInstanceOf(t,this.javaLangClass().handle))return this.getClassName(t);if(this.isInstanceOf(t,this.javaLangReflectGenericArrayType().handle))return this.getArrayTypeName(t);if(this.isInstanceOf(t,this.javaLangReflectParameterizedType().handle)){let r=n(this.handle,t,this.javaLangReflectParameterizedType().getRawType);this.throwIfExceptionPending();let o;try{o=this.getTypeName(r)}finally{this.deleteLocalRef(r)}return e&&(o+="<"+this.getActualTypeArgument(t)+">"),o}else return this.isInstanceOf(t,this.javaLangReflectTypeVariable().handle)||this.isInstanceOf(t,this.javaLangReflectWildcardType().handle),"java.lang.Object"};b.prototype.getArrayTypeName=function(t){let e=this.vaMethod("pointer",[]);if(this.isInstanceOf(t,this.javaLangClass().handle))return this.getClassName(t);if(this.isInstanceOf(t,this.javaLangReflectGenericArrayType().handle)){let n=e(this.handle,t,this.javaLangReflectGenericArrayType().getGenericComponentType);this.throwIfExceptionPending();try{return"[L"+this.getTypeName(n)+";"}finally{this.deleteLocalRef(n)}}else return"[Ljava.lang.Object;"};b.prototype.stringFromJni=function(t){let e=this.getStringChars(t);if(e.isNull())throw new Error("Unable to access string");try{let n=this.getStringLength(t);return e.readUtf16String(n)}finally{this.releaseStringChars(t,e)}};var Qr=65542,Xe=Process.pointerSize,Tn=Process.getCurrentThreadId(),Ge=new Map,pt=new Map;function Ae(t){let e=t.vm,n=null,r=null,o=null;function s(){let c=e.readPointer(),a={exceptions:"propagate"};n=new NativeFunction(c.add(4*Xe).readPointer(),"int32",["pointer","pointer","pointer"],a),r=new NativeFunction(c.add(5*Xe).readPointer(),"int32",["pointer"],a),o=new NativeFunction(c.add(6*Xe).readPointer(),"int32",["pointer","pointer","int32"],a)}this.handle=e,this.perform=function(c){let a=Process.getCurrentThreadId(),l=i(a);if(l!==null)return c(l);let d=this._tryGetEnv(),f=d!==null;f||(d=this.attachCurrentThread(),Ge.set(a,!0)),this.link(a,d);try{return c(d)}finally{let p=a===Tn;if(p||this.unlink(a),!f&&!p){let u=Ge.get(a);Ge.delete(a),u&&this.detachCurrentThread()}}},this.attachCurrentThread=function(){let c=Memory.alloc(Xe);return de("VM::AttachCurrentThread",n(e,c,NULL)),new b(c.readPointer(),this)},this.detachCurrentThread=function(){de("VM::DetachCurrentThread",r(e))},this.preventDetachDueToClassLoader=function(){let c=Process.getCurrentThreadId();Ge.has(c)&&Ge.set(c,!1)},this.getEnv=function(){let c=i(Process.getCurrentThreadId());if(c!==null)return c;let a=Memory.alloc(Xe),l=o(e,a,Qr);if(l===-2)throw new Error("Current thread is not attached to the Java VM; please move this code inside a Java.perform() callback");return de("VM::GetEnv",l),new b(a.readPointer(),this)},this.tryGetEnv=function(){let c=i(Process.getCurrentThreadId());return c!==null?c:this._tryGetEnv()},this._tryGetEnv=function(){let c=this.tryGetEnvHandle(Qr);return c===null?null:new b(c,this)},this.tryGetEnvHandle=function(c){let a=Memory.alloc(Xe);return o(e,a,c)!==0?null:a.readPointer()},this.makeHandleDestructor=function(c){return()=>{this.perform(a=>{a.deleteGlobalRef(c)})}},this.link=function(c,a){let l=pt.get(c);l===void 0?pt.set(c,[a,1]):l[1]++},this.unlink=function(c){let a=pt.get(c);a[1]===1?pt.delete(c):a[1]--};function i(c){let a=pt.get(c);return a===void 0?null:a[0]}s.call(this)}Ae.dispose=function(t){Ge.get(Tn)===!0&&(Ge.delete(Tn),t.detachCurrentThread())};var Ra=4,E=Process.pointerSize,{readU32:Fa,readPointer:Da,writeU32:Ua,writePointer:Ba}=NativePointer.prototype,za=1,Va=8,Ja=16,Vt=256,Ga=524288,$a=2097152,mo=1073741824,Ha=524288,Za=134217728,Yr=1048576,qa=2097152,Wa=268435456,Ka=268435456,Qa=0,Un=3,Bn=5,Kn=ptr(1).not(),Ya=2147467263,Xa=4294963200,Wt=17*E,ec=18*E,_o=12,tc=112,nc=116,rc=0,Mn=56,Xr=4,oc=8,sc=10,ic=12,ac=14,cc=28,lc=36,dc=0,uc=1,fc=2,pc=3,hc=4,mc=5,_c=6,gc=7,eo=2147483648,yc=28,gt=3*E,bc=3*E,vc=1,Ec=1,go=le(xc),Sc=le($c),ge=le(Zc),tt=le(qc),wc=le(Wc),Ic=le(ol),vt=le(Xc),yo=le(el),te=le(tl),Qn=le(nl),Ac=le(cl),Nc=Process.arch==="ia32"?ql:Zl,K={exceptions:"propagate"},ht={},kn=null,xn=null,bo=null,oe=null,Yn=[],Jt=new Map,vo=[],On=null,to=0,no=!1,ro=!1,mt=null,Cc=[],Pn=null,Ut=null;function G(){return kn===null&&(kn=Tc()),kn}function Tc(){let t=Process.enumerateModules().filter(u=>/^lib(art|dvm).so$/.test(u.name)).filter(u=>!/\/system\/fake-libs/.test(u.path));if(t.length===0)return null;let e=t[0],n=e.name.indexOf("art")!==-1?"art":"dalvik",r=n==="art",o={module:e,find(u){let{module:m}=this,h=m.findExportByName(u);return h===null&&(h=m.findSymbolByName(u)),h},flavor:n,addLocalReference:null};o.isApiLevel34OrApexEquivalent=r&&(o.find("_ZN3art7AppInfo29GetPrimaryApkReferenceProfileEv")!==null||o.find("_ZN3art6Thread15RunFlipFunctionEPS0_")!==null);let s=r?{functions:{JNI_GetCreatedJavaVMs:["JNI_GetCreatedJavaVMs","int",["pointer","int","pointer"]],artInterpreterToCompiledCodeBridge:function(u){this.artInterpreterToCompiledCodeBridge=u},_ZN3art9JavaVMExt12AddGlobalRefEPNS_6ThreadENS_6ObjPtrINS_6mirror6ObjectEEE:["art::JavaVMExt::AddGlobalRef","pointer",["pointer","pointer","pointer"]],_ZN3art9JavaVMExt12AddGlobalRefEPNS_6ThreadEPNS_6mirror6ObjectE:["art::JavaVMExt::AddGlobalRef","pointer",["pointer","pointer","pointer"]],_ZN3art17ReaderWriterMutex13ExclusiveLockEPNS_6ThreadE:["art::ReaderWriterMutex::ExclusiveLock","void",["pointer","pointer"]],_ZN3art17ReaderWriterMutex15ExclusiveUnlockEPNS_6ThreadE:["art::ReaderWriterMutex::ExclusiveUnlock","void",["pointer","pointer"]],_ZN3art22IndirectReferenceTable3AddEjPNS_6mirror6ObjectE:function(u){this["art::IndirectReferenceTable::Add"]=new NativeFunction(u,"pointer",["pointer","uint","pointer"],K)},_ZN3art22IndirectReferenceTable3AddENS_15IRTSegmentStateENS_6ObjPtrINS_6mirror6ObjectEEE:function(u){this["art::IndirectReferenceTable::Add"]=new NativeFunction(u,"pointer",["pointer","uint","pointer"],K)},_ZN3art9JavaVMExt12DecodeGlobalEPv:function(u){let m;te()>=26?m=Nc(u,["pointer","pointer"]):m=new NativeFunction(u,"pointer",["pointer","pointer"],K),this["art::JavaVMExt::DecodeGlobal"]=function(h,_,g){return m(h,g)}},_ZN3art9JavaVMExt12DecodeGlobalEPNS_6ThreadEPv:["art::JavaVMExt::DecodeGlobal","pointer",["pointer","pointer","pointer"]],_ZNK3art6Thread19DecodeGlobalJObjectEP8_jobject:["art::Thread::DecodeJObject","pointer",["pointer","pointer"]],_ZNK3art6Thread13DecodeJObjectEP8_jobject:["art::Thread::DecodeJObject","pointer",["pointer","pointer"]],_ZN3art10ThreadList10SuspendAllEPKcb:["art::ThreadList::SuspendAll","void",["pointer","pointer","bool"]],_ZN3art10ThreadList10SuspendAllEv:function(u){let m=new NativeFunction(u,"void",["pointer"],K);this["art::ThreadList::SuspendAll"]=function(h,_,g){return m(h)}},_ZN3art10ThreadList9ResumeAllEv:["art::ThreadList::ResumeAll","void",["pointer"]],_ZN3art11ClassLinker12VisitClassesEPNS_12ClassVisitorE:["art::ClassLinker::VisitClasses","void",["pointer","pointer"]],_ZN3art11ClassLinker12VisitClassesEPFbPNS_6mirror5ClassEPvES4_:function(u){let m=new NativeFunction(u,"void",["pointer","pointer","pointer"],K);this["art::ClassLinker::VisitClasses"]=function(h,_){m(h,_,NULL)}},_ZNK3art11ClassLinker17VisitClassLoadersEPNS_18ClassLoaderVisitorE:["art::ClassLinker::VisitClassLoaders","void",["pointer","pointer"]],_ZN3art2gc4Heap12VisitObjectsEPFvPNS_6mirror6ObjectEPvES5_:["art::gc::Heap::VisitObjects","void",["pointer","pointer","pointer"]],_ZN3art2gc4Heap12GetInstancesERNS_24VariableSizedHandleScopeENS_6HandleINS_6mirror5ClassEEEiRNSt3__16vectorINS4_INS5_6ObjectEEENS8_9allocatorISB_EEEE:["art::gc::Heap::GetInstances","void",["pointer","pointer","pointer","int","pointer"]],_ZN3art2gc4Heap12GetInstancesERNS_24VariableSizedHandleScopeENS_6HandleINS_6mirror5ClassEEEbiRNSt3__16vectorINS4_INS5_6ObjectEEENS8_9allocatorISB_EEEE:function(u){let m=new NativeFunction(u,"void",["pointer","pointer","pointer","bool","int","pointer"],K);this["art::gc::Heap::GetInstances"]=function(h,_,g,v,A){m(h,_,g,0,v,A)}},_ZN3art12StackVisitorC2EPNS_6ThreadEPNS_7ContextENS0_13StackWalkKindEjb:["art::StackVisitor::StackVisitor","void",["pointer","pointer","pointer","uint","uint","bool"]],_ZN3art12StackVisitorC2EPNS_6ThreadEPNS_7ContextENS0_13StackWalkKindEmb:["art::StackVisitor::StackVisitor","void",["pointer","pointer","pointer","uint","size_t","bool"]],_ZN3art12StackVisitor9WalkStackILNS0_16CountTransitionsE0EEEvb:["art::StackVisitor::WalkStack","void",["pointer","bool"]],_ZNK3art12StackVisitor9GetMethodEv:["art::StackVisitor::GetMethod","pointer",["pointer"]],_ZNK3art12StackVisitor16DescribeLocationEv:function(u){this["art::StackVisitor::DescribeLocation"]=zt(u,["pointer"])},_ZNK3art12StackVisitor24GetCurrentQuickFrameInfoEv:function(u){this["art::StackVisitor::GetCurrentQuickFrameInfo"]=al(u)},_ZN3art7Context6CreateEv:["art::Context::Create","pointer",[]],_ZN3art6Thread18GetLongJumpContextEv:["art::Thread::GetLongJumpContext","pointer",["pointer"]],_ZN3art6mirror5Class13GetDescriptorEPNSt3__112basic_stringIcNS2_11char_traitsIcEENS2_9allocatorIcEEEE:function(u){this["art::mirror::Class::GetDescriptor"]=u},_ZN3art6mirror5Class11GetLocationEv:function(u){this["art::mirror::Class::GetLocation"]=zt(u,["pointer"])},_ZN3art9ArtMethod12PrettyMethodEb:function(u){this["art::ArtMethod::PrettyMethod"]=zt(u,["pointer","bool"])},_ZN3art12PrettyMethodEPNS_9ArtMethodEb:function(u){this["art::ArtMethod::PrettyMethodNullSafe"]=zt(u,["pointer","bool"])},_ZN3art6Thread14CurrentFromGdbEv:["art::Thread::CurrentFromGdb","pointer",[]],_ZN3art6mirror6Object5CloneEPNS_6ThreadE:function(u){this["art::mirror::Object::Clone"]=new NativeFunction(u,"pointer",["pointer","pointer"],K)},_ZN3art6mirror6Object5CloneEPNS_6ThreadEm:function(u){let m=new NativeFunction(u,"pointer",["pointer","pointer","pointer"],K);this["art::mirror::Object::Clone"]=function(h,_){let g=NULL;return m(h,_,g)}},_ZN3art6mirror6Object5CloneEPNS_6ThreadEj:function(u){let m=new NativeFunction(u,"pointer",["pointer","pointer","uint"],K);this["art::mirror::Object::Clone"]=function(h,_){return m(h,_,0)}},_ZN3art3Dbg14SetJdwpAllowedEb:["art::Dbg::SetJdwpAllowed","void",["bool"]],_ZN3art3Dbg13ConfigureJdwpERKNS_4JDWP11JdwpOptionsE:["art::Dbg::ConfigureJdwp","void",["pointer"]],_ZN3art31InternalDebuggerControlCallback13StartDebuggerEv:["art::InternalDebuggerControlCallback::StartDebugger","void",["pointer"]],_ZN3art3Dbg9StartJdwpEv:["art::Dbg::StartJdwp","void",[]],_ZN3art3Dbg8GoActiveEv:["art::Dbg::GoActive","void",[]],_ZN3art3Dbg21RequestDeoptimizationERKNS_21DeoptimizationRequestE:["art::Dbg::RequestDeoptimization","void",["pointer"]],_ZN3art3Dbg20ManageDeoptimizationEv:["art::Dbg::ManageDeoptimization","void",[]],_ZN3art15instrumentation15Instrumentation20EnableDeoptimizationEv:["art::Instrumentation::EnableDeoptimization","void",["pointer"]],_ZN3art15instrumentation15Instrumentation20DeoptimizeEverythingEPKc:["art::Instrumentation::DeoptimizeEverything","void",["pointer","pointer"]],_ZN3art15instrumentation15Instrumentation20DeoptimizeEverythingEv:function(u){let m=new NativeFunction(u,"void",["pointer"],K);this["art::Instrumentation::DeoptimizeEverything"]=function(h,_){m(h)}},_ZN3art7Runtime19DeoptimizeBootImageEv:["art::Runtime::DeoptimizeBootImage","void",["pointer"]],_ZN3art15instrumentation15Instrumentation10DeoptimizeEPNS_9ArtMethodE:["art::Instrumentation::Deoptimize","void",["pointer","pointer"]],_ZN3art3jni12JniIdManager14DecodeMethodIdEP10_jmethodID:["art::jni::JniIdManager::DecodeMethodId","pointer",["pointer","pointer"]],_ZN3art3jni12JniIdManager13DecodeFieldIdEP9_jfieldID:["art::jni::JniIdManager::DecodeFieldId","pointer",["pointer","pointer"]],_ZN3art11interpreter18GetNterpEntryPointEv:["art::interpreter::GetNterpEntryPoint","pointer",[]],_ZN3art7Monitor17TranslateLocationEPNS_9ArtMethodEjPPKcPi:["art::Monitor::TranslateLocation","void",["pointer","uint32","pointer","pointer"]]},variables:{_ZN3art3Dbg9gRegistryE:function(u){this.isJdwpStarted=()=>!u.readPointer().isNull()},_ZN3art3Dbg15gDebuggerActiveE:function(u){this.isDebuggerActive=()=>!!u.readU8()}},optionals:new Set(["artInterpreterToCompiledCodeBridge","_ZN3art9JavaVMExt12AddGlobalRefEPNS_6ThreadENS_6ObjPtrINS_6mirror6ObjectEEE","_ZN3art9JavaVMExt12AddGlobalRefEPNS_6ThreadEPNS_6mirror6ObjectE","_ZN3art9JavaVMExt12DecodeGlobalEPv","_ZN3art9JavaVMExt12DecodeGlobalEPNS_6ThreadEPv","_ZNK3art6Thread19DecodeGlobalJObjectEP8_jobject","_ZNK3art6Thread13DecodeJObjectEP8_jobject","_ZN3art10ThreadList10SuspendAllEPKcb","_ZN3art10ThreadList10SuspendAllEv","_ZN3art11ClassLinker12VisitClassesEPNS_12ClassVisitorE","_ZN3art11ClassLinker12VisitClassesEPFbPNS_6mirror5ClassEPvES4_","_ZNK3art11ClassLinker17VisitClassLoadersEPNS_18ClassLoaderVisitorE","_ZN3art6mirror6Object5CloneEPNS_6ThreadE","_ZN3art6mirror6Object5CloneEPNS_6ThreadEm","_ZN3art6mirror6Object5CloneEPNS_6ThreadEj","_ZN3art22IndirectReferenceTable3AddEjPNS_6mirror6ObjectE","_ZN3art22IndirectReferenceTable3AddENS_15IRTSegmentStateENS_6ObjPtrINS_6mirror6ObjectEEE","_ZN3art2gc4Heap12VisitObjectsEPFvPNS_6mirror6ObjectEPvES5_","_ZN3art2gc4Heap12GetInstancesERNS_24VariableSizedHandleScopeENS_6HandleINS_6mirror5ClassEEEiRNSt3__16vectorINS4_INS5_6ObjectEEENS8_9allocatorISB_EEEE","_ZN3art2gc4Heap12GetInstancesERNS_24VariableSizedHandleScopeENS_6HandleINS_6mirror5ClassEEEbiRNSt3__16vectorINS4_INS5_6ObjectEEENS8_9allocatorISB_EEEE","_ZN3art12StackVisitorC2EPNS_6ThreadEPNS_7ContextENS0_13StackWalkKindEjb","_ZN3art12StackVisitorC2EPNS_6ThreadEPNS_7ContextENS0_13StackWalkKindEmb","_ZN3art12StackVisitor9WalkStackILNS0_16CountTransitionsE0EEEvb","_ZNK3art12StackVisitor9GetMethodEv","_ZNK3art12StackVisitor16DescribeLocationEv","_ZNK3art12StackVisitor24GetCurrentQuickFrameInfoEv","_ZN3art7Context6CreateEv","_ZN3art6Thread18GetLongJumpContextEv","_ZN3art6mirror5Class13GetDescriptorEPNSt3__112basic_stringIcNS2_11char_traitsIcEENS2_9allocatorIcEEEE","_ZN3art6mirror5Class11GetLocationEv","_ZN3art9ArtMethod12PrettyMethodEb","_ZN3art12PrettyMethodEPNS_9ArtMethodEb","_ZN3art3Dbg13ConfigureJdwpERKNS_4JDWP11JdwpOptionsE","_ZN3art31InternalDebuggerControlCallback13StartDebuggerEv","_ZN3art3Dbg15gDebuggerActiveE","_ZN3art15instrumentation15Instrumentation20EnableDeoptimizationEv","_ZN3art15instrumentation15Instrumentation20DeoptimizeEverythingEPKc","_ZN3art15instrumentation15Instrumentation20DeoptimizeEverythingEv","_ZN3art7Runtime19DeoptimizeBootImageEv","_ZN3art15instrumentation15Instrumentation10DeoptimizeEPNS_9ArtMethodE","_ZN3art3Dbg9StartJdwpEv","_ZN3art3Dbg8GoActiveEv","_ZN3art3Dbg21RequestDeoptimizationERKNS_21DeoptimizationRequestE","_ZN3art3Dbg20ManageDeoptimizationEv","_ZN3art3Dbg9gRegistryE","_ZN3art3jni12JniIdManager14DecodeMethodIdEP10_jmethodID","_ZN3art3jni12JniIdManager13DecodeFieldIdEP9_jfieldID","_ZN3art11interpreter18GetNterpEntryPointEv","_ZN3art7Monitor17TranslateLocationEPNS_9ArtMethodEjPPKcPi"])}:{functions:{_Z20dvmDecodeIndirectRefP6ThreadP8_jobject:["dvmDecodeIndirectRef","pointer",["pointer","pointer"]],_Z15dvmUseJNIBridgeP6MethodPv:["dvmUseJNIBridge","void",["pointer","pointer"]],_Z20dvmHeapSourceGetBasev:["dvmHeapSourceGetBase","pointer",[]],_Z21dvmHeapSourceGetLimitv:["dvmHeapSourceGetLimit","pointer",[]],_Z16dvmIsValidObjectPK6Object:["dvmIsValidObject","uint8",["pointer"]],JNI_GetCreatedJavaVMs:["JNI_GetCreatedJavaVMs","int",["pointer","int","pointer"]]},variables:{gDvmJni:function(u){this.gDvmJni=u},gDvm:function(u){this.gDvm=u}}},{functions:i={},variables:c={},optionals:a=new Set}=s,l=[];for(let[u,m]of Object.entries(i)){let h=o.find(u);h!==null?typeof m=="function"?m.call(o,h):o[m[0]]=new NativeFunction(h,m[1],m[2],K):a.has(u)||l.push(u)}for(let[u,m]of Object.entries(c)){let h=o.find(u);h!==null?m.call(o,h):a.has(u)||l.push(u)}if(l.length>0)throw new Error("Java API only partially available; please file a bug. Missing: "+l.join(", "));let d=Memory.alloc(E),f=Memory.alloc(Ra);if(de("JNI_GetCreatedJavaVMs",o.JNI_GetCreatedJavaVMs(d,1,f)),f.readInt()===0)return null;if(o.vm=d.readPointer(),r){let u=te(),m;u>=27?m=33554432:u>=24?m=16777216:m=0,o.kAccCompileDontBother=m;let h=o.vm.add(E).readPointer();o.artRuntime=h;let _=go(o),g=_.offset,v=g.instrumentation;o.artInstrumentation=v!==null?h.add(v):null,Qn()>=36e7&&o.artInstrumentation!=null&&(o.artInstrumentation=o.artInstrumentation.readPointer()),o.artHeap=h.add(g.heap).readPointer(),o.artThreadList=h.add(g.threadList).readPointer();let C=h.add(g.classLinker).readPointer(),x=Hc(h,_).offset,P=C.add(x.quickResolutionTrampoline).readPointer(),k=C.add(x.quickImtConflictTrampoline).readPointer(),M=C.add(x.quickGenericJniTrampoline).readPointer(),S=C.add(x.quickToInterpreterBridgeTrampoline).readPointer();o.artClassLinker={address:C,quickResolutionTrampoline:P,quickImtConflictTrampoline:k,quickGenericJniTrampoline:M,quickToInterpreterBridgeTrampoline:S};let T=new Ae(o);o.artQuickGenericJniTrampoline=jn(M,T),o.artQuickToInterpreterBridge=jn(S,T),o.artQuickResolutionTrampoline=jn(P,T),o["art::JavaVMExt::AddGlobalRef"]===void 0&&(o["art::JavaVMExt::AddGlobalRef"]=zl(o)),o["art::JavaVMExt::DecodeGlobal"]===void 0&&(o["art::JavaVMExt::DecodeGlobal"]=Vl(o)),o["art::ArtMethod::PrettyMethod"]===void 0&&(o["art::ArtMethod::PrettyMethod"]=o["art::ArtMethod::PrettyMethodNullSafe"]),o["art::interpreter::GetNterpEntryPoint"]!==void 0?o.artNterpEntryPoint=o["art::interpreter::GetNterpEntryPoint"]():o.artNterpEntryPoint=o.find("ExecuteNterpImpl"),oe=ul(o,T),Hl(o);let O=null;Object.defineProperty(o,"jvmti",{get(){return O===null&&(O=[Lc(T,this.artRuntime)]),O[0]}})}let p=e.enumerateImports().filter(u=>u.name.indexOf("_Z")===0).reduce((u,m)=>(u[m.name]=m.address,u),{});return o.$new=new NativeFunction(p._Znwm||p._Znwj,"pointer",["ulong"],K),o.$delete=new NativeFunction(p._ZdlPv,"void",["pointer"],K),bo=r?Hn:Zn,o}function Lc(t,e){let n=null;return t.perform(()=>{let r=G().find("_ZN3art7Runtime18EnsurePluginLoadedEPKcPNSt3__112basic_stringIcNS3_11char_traitsIcEENS3_9allocatorIcEEEE");if(r===null)return;let o=new NativeFunction(r,"bool",["pointer","pointer","pointer"]),s=Memory.alloc(E);if(!o(e,Memory.allocUtf8String("libopenjdkjvmti.so"),s))return;let c=Pt.v1_2|1073741824,a=t.tryGetEnvHandle(c);if(a===null)return;n=new ke(a,t);let l=Memory.alloc(8);l.writeU64(jt.canTagObjects),n.addCapabilities(l)!==0&&(n=null)}),n}function Mc(t,e){G().flavor==="art"&&t.getClassName(e)}function kc(t){return{offset:E===4?{globalsLock:32,globals:72}:{globalsLock:64,globals:112}}}function xc(t){let e=t.vm,n=t.artRuntime,r=E===4?200:384,o=r+100*E,s=te(),i=yo(),{isApiLevel34OrApexEquivalent:c}=t,a=null;for(let d=r;d!==o;d+=E)if(n.add(d).readPointer().equals(e)){let p,u=null;s>=33||i==="Tiramisu"||c?(p=[d-4*E],u=d-E):s>=30||i==="R"?(p=[d-3*E,d-4*E],u=d-E):s>=29?p=[d-2*E]:s>=27?p=[d-gt-3*E]:p=[d-gt-2*E];for(let m of p){let h=m-E,_=h-E,g;c?g=_-9*E:s>=24?g=_-8*E:s>=23?g=_-7*E:g=_-4*E;let v={offset:{heap:g,threadList:_,internTable:h,classLinker:m,jniIdManager:u}};if(Eo(n,v)!==null){a=v;break}}break}if(a===null)throw new Error("Unable to determine Runtime field offsets");let l=Qn()>=36e7;return a.offset.instrumentation=l?Dc(t):Pc(t),a.offset.jniIdsIndirection=Vc(t),a}var Oc={ia32:oo,x64:oo,arm:jc,arm64:Rc};function Pc(t){let e=t["art::Runtime::DeoptimizeBootImage"];return e===void 0?null:xe(e,Oc[Process.arch],{limit:30})}function oo(t){if(t.mnemonic!=="lea")return null;let e=t.operands[1].value.disp;return e<256||e>1024?null:e}function jc(t){if(t.mnemonic!=="add.w")return null;let e=t.operands;if(e.length!==3)return null;let n=e[2];return n.type!=="imm"?null:n.value}function Rc(t){if(t.mnemonic!=="add")return null;let e=t.operands;if(e.length!==3||e[0].value==="sp"||e[1].value==="sp")return null;let n=e[2];if(n.type!=="imm")return null;let r=n.value.valueOf();return r<256||r>1024?null:r}var Fc={ia32:so,x64:so,arm:Uc,arm64:Bc};function Dc(t){let e=t["art::Runtime::DeoptimizeBootImage"];return e===void 0?null:xe(e,Fc[Process.arch],{limit:30})}function so(t){if(t.mnemonic!=="mov")return null;let e=t.operands;if(e[0].value!=="rax")return null;let r=e[1];if(r.type!=="mem")return null;let o=r.value;if(o.base!=="rdi")return null;let s=o.disp;return s<256||s>1024?null:s}function Uc(t){return null}function Bc(t){if(t.mnemonic!=="ldr")return null;let e=t.operands;if(e[0].value==="x0")return null;let n=e[1].value;if(n.base!=="x0")return null;let r=n.disp;return r<256||r>1024?null:r}var zc={ia32:io,x64:io,arm:Jc,arm64:Gc};function Vc(t){let e=t.find("_ZN3art7Runtime12SetJniIdTypeENS_9JniIdTypeE");if(e===null)return null;let n=xe(e,zc[Process.arch],{limit:20});if(n===null)throw new Error("Unable to determine Runtime.jni_ids_indirection_ offset");return n}function io(t){return t.mnemonic==="cmp"?t.operands[0].value.disp:null}function Jc(t){return t.mnemonic==="ldr.w"?t.operands[1].value.disp:null}function Gc(t,e){if(e===null)return null;let{mnemonic:n}=t,{mnemonic:r}=e;return n==="cmp"&&r==="ldr"||n==="bl"&&r==="str"?e.operands[1].value.disp:null}function $c(){let e={"4-21":136,"4-22":136,"4-23":172,"4-24":196,"4-25":196,"4-26":196,"4-27":196,"4-28":212,"4-29":172,"4-30":180,"4-31":180,"8-21":224,"8-22":224,"8-23":296,"8-24":344,"8-25":344,"8-26":352,"8-27":352,"8-28":392,"8-29":328,"8-30":336,"8-31":336}[`${E}-${te()}`];if(e===void 0)throw new Error("Unable to determine Instrumentation field offsets");return{offset:{forcedInterpretOnly:4,deoptimizationEnabled:e}}}function Hc(t,e){let n=Eo(t,e);if(n===null)throw new Error("Unable to determine ClassLinker field offsets");return n}function Eo(t,e){if(xn!==null)return xn;let{classLinker:n,internTable:r}=e.offset,o=t.add(n).readPointer(),s=t.add(r).readPointer(),i=E===4?100:200,c=i+100*E,a=te(),l=null;for(let d=i;d!==c;d+=E)if(o.add(d).readPointer().equals(s)){let p;a>=30||yo()==="R"?p=6:a>=29?p=4:a>=23?p=3:p=5;let u=d+p*E,m;a>=23?m=u-2*E:m=u-3*E,l={offset:{quickResolutionTrampoline:m,quickImtConflictTrampoline:u-E,quickGenericJniTrampoline:u,quickToInterpreterBridgeTrampoline:u+E}};break}return l!==null&&(xn=l),l}function Xn(t){let n=null;return t.perform(r=>{let o=Kt(t),s=ge(t),i={artArrayLengthSize:4,artArrayEntrySize:o.size,artArrayMax:50},c={artArrayLengthSize:E,artArrayEntrySize:s.size,artArrayMax:100},a=(p,u,m)=>{let h=p.add(u).readPointer();if(h.isNull())return null;let _=m===4?h.readU32():h.readU64().valueOf();return _<=0?null:{length:_,data:h.add(m)}},l=(p,u,m,h)=>{try{let _=a(p,u,h.artArrayLengthSize);if(_===null)return!1;let g=Math.min(_.length,h.artArrayMax);for(let v=0;v!==g;v++)if(_.data.add(v*h.artArrayEntrySize).equals(m))return!0}catch{}return!1},d=r.findClass("java/lang/Thread"),f=r.newGlobalRef(d);try{let p;ve(t,r,M=>{p=G()["art::JavaVMExt::DecodeGlobal"](t,M,f)});let u=lo(r.getFieldId(f,"name","Ljava/lang/String;")),m=lo(r.getStaticFieldId(f,"MAX_PRIORITY","I")),h=-1,_=-1;for(let M=0;M!==256;M+=4)h===-1&&l(p,M,m,i)&&(h=M),_===-1&&l(p,M,u,i)&&(_=M);if(_===-1||h===-1)throw new Error("Unable to find fields in java/lang/Thread; please file a bug");let g=_!==h?h:0,v=_,A=-1,C=ir(r.getMethodId(f,"getName","()Ljava/lang/String;"));for(let M=0;M!==256;M+=4)A===-1&&l(p,M,C,c)&&(A=M);if(A===-1)throw new Error("Unable to find methods in java/lang/Thread; please file a bug");let x=-1,k=a(p,A,c.artArrayLengthSize).length;for(let M=A;M!==256;M+=4)if(p.add(M).readU16()===k){x=M;break}if(x===-1)throw new Error("Unable to find copied methods in java/lang/Thread; please file a bug");n={offset:{ifields:v,methods:A,sfields:g,copiedMethodsOffset:x}}}finally{r.deleteLocalRef(d),r.deleteGlobalRef(f)}}),n}function Zc(t){let e=G(),n;return t.perform(r=>{let o=r.findClass("android/os/Process"),s=ir(r.getStaticMethodId(o,"getElapsedCpuTime","()J"));r.deleteLocalRef(o);let i=Process.getModuleByName("libandroid_runtime.so"),c=i.base,a=c.add(i.size),l=te(),d=l<=21?8:E,f=za|Va|Ja|Vt,p=~(mo|Wa|qa)>>>0,u=null,m=null,h=2;for(let v=0;v!==64&&h!==0;v+=4){let A=s.add(v);if(u===null){let C=A.readPointer();C.compare(c)>=0&&C.compare(a)<0&&(u=v,h--)}m===null&&(A.readU32()&p)===f&&(m=v,h--)}if(h!==0)throw new Error("Unable to determine ArtMethod field offsets");let _=u+d;n={size:l<=21?_+32:_+E,offset:{jniCode:u,quickCode:_,accessFlags:m}},"artInterpreterToCompiledCodeBridge"in e&&(n.offset.interpreterCode=u-d)}),n}function Kt(t){let e=te();return e>=23?{size:16,offset:{accessFlags:4}}:e>=21?{size:24,offset:{accessFlags:12}}:null}function qc(t){let e=te(),n;return t.perform(r=>{let o=Qt(r),s=r.handle,i=null,c=null,a=null,l=null,d=null,f=null;for(let p=144;p!==256;p+=E)if(o.add(p).readPointer().equals(s)){c=p-6*E,d=p-4*E,f=p+2*E,e<=22&&(c-=E,i=c-E-72-12,a=p+6*E,d-=E,f-=E),l=p+9*E,e<=22&&(l+=2*E+4,E===8&&(l+=4)),e>=23&&(l+=E);break}if(l===null)throw new Error("Unable to determine ArtThread field offsets");n={offset:{isExceptionReportedToInstrumentation:i,exception:c,throwLocation:a,topHandleScope:l,managedStack:d,self:f}}}),n}function Wc(){return te()>=23?{offset:{topQuickFrame:0,link:E}}:{offset:{topQuickFrame:2*E,link:0}}}var Kc={ia32:ao,x64:ao,arm:Qc,arm64:Yc};function jn(t,e){let n;return e.perform(r=>{let o=Qt(r),s=Kc[Process.arch],i=Instruction.parse(t),c=s(i);c!==null?n=o.add(c).readPointer():n=t}),n}function ao(t){return t.mnemonic==="jmp"?t.operands[0].value.disp:null}function Qc(t){return t.mnemonic==="ldr.w"?t.operands[1].value.disp:null}function Yc(t){return t.mnemonic==="ldr"?t.operands[1].value.disp:null}function Qt(t){return t.handle.add(E).readPointer()}function Xc(){return er("ro.build.version.release")}function el(){return er("ro.build.version.codename")}function tl(){return parseInt(er("ro.build.version.sdk"),10)}function nl(){try{let t=File.readAllText("/proc/self/mountinfo"),e=null,n=new Map;for(let o of t.trimEnd().split(`
`)){let s=o.split(" "),i=s[4];if(!i.startsWith("/apex/com.android.art"))continue;let c=s[10];i.includes("@")?n.set(c,i.split("@")[1]):e=c}let r=n.get(e);return r!==void 0?parseInt(r):co()}catch{return co()}}function co(){return te()*1e7}var Rn=null,rl=92;function er(t){Rn===null&&(Rn=new NativeFunction(Process.getModuleByName("libc.so").getExportByName("__system_property_get"),"int",["pointer","pointer"],K));let e=Memory.alloc(rl);return Rn(Memory.allocUtf8String(t),e),e.readUtf8String()}function ve(t,e,n){let r=Ic(t,e),o=Qt(e).toString();if(ht[o]=n,r(e.handle),ht[o]!==void 0)throw delete ht[o],new Error("Unable to perform state transition; please file a bug")}function ol(t,e){let n=new NativeCallback(sl,"void",["pointer"]);return Io(t,e,n)}function sl(t){let e=t.toString(),n=ht[e];delete ht[e],n(t)}function tr(t){let e=G(),n=e.artThreadList;e["art::ThreadList::SuspendAll"](n,Memory.allocUtf8String("frida"),!1?1:0);try{t()}finally{e["art::ThreadList::ResumeAll"](n)}}var zn=class{constructor(e){let n=Memory.alloc(4*E),r=n.add(E);n.writePointer(r);let o=new NativeCallback((s,i)=>e(i)===!0?1:0,"bool",["pointer","pointer"]);r.add(2*E).writePointer(o),this.handle=n,this._onVisit=o}};function nr(t){return G()["art::ClassLinker::VisitClasses"]instanceof NativeFunction?new zn(t):new NativeCallback(n=>t(n)===!0?1:0,"bool",["pointer","pointer"])}var Vn=class{constructor(e){let n=Memory.alloc(4*E),r=n.add(E);n.writePointer(r);let o=new NativeCallback((s,i)=>{e(i)},"void",["pointer","pointer"]);r.add(2*E).writePointer(o),this.handle=n,this._onVisit=o}};function rr(t){return new Vn(t)}var il={"include-inlined-frames":0,"skip-inlined-frames":1},Jn=class{constructor(e,n,r,o=0,s=!0){let i=G(),c=512,a=3*E,l=Memory.alloc(c+a);i["art::StackVisitor::StackVisitor"](l,e,n,il[r],o,s?1:0);let d=l.add(c);l.writePointer(d);let f=new NativeCallback(this._visitFrame.bind(this),"bool",["pointer"]);d.add(2*E).writePointer(f),this.handle=l,this._onVisitFrame=f;let p=l.add(E===4?12:24);this._curShadowFrame=p,this._curQuickFrame=p.add(E),this._curQuickFramePc=p.add(2*E),this._curOatQuickMethodHeader=p.add(3*E),this._getMethodImpl=i["art::StackVisitor::GetMethod"],this._descLocImpl=i["art::StackVisitor::DescribeLocation"],this._getCQFIImpl=i["art::StackVisitor::GetCurrentQuickFrameInfo"]}walkStack(e=!1){G()["art::StackVisitor::WalkStack"](this.handle,e?1:0)}_visitFrame(){return this.visitFrame()?1:0}visitFrame(){throw new Error("Subclass must implement visitFrame")}getMethod(){let e=this._getMethodImpl(this.handle);return e.isNull()?null:new Gt(e)}getCurrentQuickFramePc(){return this._curQuickFramePc.readPointer()}getCurrentQuickFrame(){return this._curQuickFrame.readPointer()}getCurrentShadowFrame(){return this._curShadowFrame.readPointer()}describeLocation(){let e=new Zt;return this._descLocImpl(e,this.handle),e.disposeToString()}getCurrentOatQuickMethodHeader(){return this._curOatQuickMethodHeader.readPointer()}getCurrentQuickFrameInfo(){return this._getCQFIImpl(this.handle)}},Gt=class{constructor(e){this.handle=e}prettyMethod(e=!0){let n=new Zt;return G()["art::ArtMethod::PrettyMethod"](n,this.handle,e?1:0),n.disposeToString()}toString(){return`ArtMethod(handle=${this.handle})`}};function al(t){return function(e){let n=Memory.alloc(12);return Ac(t)(n,e),{frameSizeInBytes:n.readU32(),coreSpillMask:n.add(4).readU32(),fpSpillMask:n.add(8).readU32()}}}function cl(t){let e=NULL;switch(Process.arch){case"ia32":e=et(32,n=>{n.putMovRegRegOffsetPtr("ecx","esp",4),n.putMovRegRegOffsetPtr("edx","esp",8),n.putCallAddressWithArguments(t,["ecx","edx"]),n.putMovRegReg("esp","ebp"),n.putPopReg("ebp"),n.putRet()});break;case"x64":e=et(32,n=>{n.putPushReg("rdi"),n.putCallAddressWithArguments(t,["rsi"]),n.putPopReg("rdi"),n.putMovRegPtrReg("rdi","rax"),n.putMovRegOffsetPtrReg("rdi",8,"edx"),n.putRet()});break;case"arm":e=et(16,n=>{n.putCallAddressWithArguments(t,["r0","r1"]),n.putPopRegs(["r0","lr"]),n.putMovRegReg("pc","lr")});break;case"arm64":e=et(64,n=>{n.putPushRegReg("x0","lr"),n.putCallAddressWithArguments(t,["x1"]),n.putPopRegReg("x2","lr"),n.putStrRegRegOffset("x0","x2",0),n.putStrRegRegOffset("w1","x2",8),n.putRet()});break}return new NativeFunction(e,"void",["pointer","pointer"],K)}var ll={ia32:globalThis.X86Relocator,x64:globalThis.X86Relocator,arm:globalThis.ThumbRelocator,arm64:globalThis.Arm64Relocator},Gn={ia32:globalThis.X86Writer,x64:globalThis.X86Writer,arm:globalThis.ThumbWriter,arm64:globalThis.Arm64Writer};function et(t,e){On===null&&(On=Memory.alloc(Process.pageSize));let n=On.add(to),r=Process.arch,o=Gn[r];return Memory.patchCode(n,t,s=>{let i=new o(s,{pc:n});if(e(i),i.flush(),i.offset>t)throw new Error(`Wrote ${i.offset}, exceeding maximum of ${t}`)}),to+=t,r==="arm"?n.or(1):n}function dl(t,e){fl(e),gl(e)}function ul(t,e){let n=tt(e).offset,r=wc().offset,o=`
#include <gum/guminterceptor.h>

extern GMutex lock;
extern GHashTable * methods;
extern GHashTable * replacements;
extern gpointer last_seen_art_method;

extern gpointer get_oat_quick_method_header_impl (gpointer method, gpointer pc);

void
init (void)
{
  g_mutex_init (&lock);
  methods = g_hash_table_new_full (NULL, NULL, NULL, NULL);
  replacements = g_hash_table_new_full (NULL, NULL, NULL, NULL);
}

void
finalize (void)
{
  g_hash_table_unref (replacements);
  g_hash_table_unref (methods);
  g_mutex_clear (&lock);
}

gboolean
is_replacement_method (gpointer method)
{
  gboolean is_replacement;

  g_mutex_lock (&lock);

  is_replacement = g_hash_table_contains (replacements, method);

  g_mutex_unlock (&lock);

  return is_replacement;
}

gpointer
get_replacement_method (gpointer original_method)
{
  gpointer replacement_method;

  g_mutex_lock (&lock);

  replacement_method = g_hash_table_lookup (methods, original_method);

  g_mutex_unlock (&lock);

  return replacement_method;
}

void
set_replacement_method (gpointer original_method,
                        gpointer replacement_method)
{
  g_mutex_lock (&lock);

  g_hash_table_insert (methods, original_method, replacement_method);
  g_hash_table_insert (replacements, replacement_method, original_method);

  g_mutex_unlock (&lock);
}

void
synchronize_replacement_methods (guint quick_code_offset,
                                 void * nterp_entrypoint,
                                 void * quick_to_interpreter_bridge)
{
  GHashTableIter iter;
  gpointer hooked_method, replacement_method;

  g_mutex_lock (&lock);

  g_hash_table_iter_init (&iter, methods);
  while (g_hash_table_iter_next (&iter, &hooked_method, &replacement_method))
  {
    void ** quick_code;

    *((uint32_t *) replacement_method) = *((uint32_t *) hooked_method);

    quick_code = hooked_method + quick_code_offset;
    if (*quick_code == nterp_entrypoint)
      *quick_code = quick_to_interpreter_bridge;
  }

  g_mutex_unlock (&lock);
}

void
delete_replacement_method (gpointer original_method)
{
  gpointer replacement_method;

  g_mutex_lock (&lock);

  replacement_method = g_hash_table_lookup (methods, original_method);
  if (replacement_method != NULL)
  {
    g_hash_table_remove (methods, original_method);
    g_hash_table_remove (replacements, replacement_method);
  }

  g_mutex_unlock (&lock);
}

gpointer
translate_method (gpointer method)
{
  gpointer translated_method;

  g_mutex_lock (&lock);

  translated_method = g_hash_table_lookup (replacements, method);

  g_mutex_unlock (&lock);

  return (translated_method != NULL) ? translated_method : method;
}

gpointer
find_replacement_method_from_quick_code (gpointer method,
                                         gpointer thread)
{
  gpointer replacement_method;
  gpointer managed_stack;
  gpointer top_quick_frame;
  gpointer link_managed_stack;
  gpointer * link_top_quick_frame;

  replacement_method = get_replacement_method (method);
  if (replacement_method == NULL)
    return NULL;

  /*
   * Stack check.
   *
   * Return NULL to indicate that the original method should be invoked, otherwise
   * return a pointer to the replacement ArtMethod.
   *
   * If the caller is our own JNI replacement stub, then a stack transition must
   * have been pushed onto the current thread's linked list.
   *
   * Therefore, we invoke the original method if the following conditions are met:
   *   1- The current managed stack is empty.
   *   2- The ArtMethod * inside the linked managed stack's top quick frame is the
   *      same as our replacement.
   */
  managed_stack = thread + ${n.managedStack};
  top_quick_frame = *((gpointer *) (managed_stack + ${r.topQuickFrame}));
  if (top_quick_frame != NULL)
    return replacement_method;

  link_managed_stack = *((gpointer *) (managed_stack + ${r.link}));
  if (link_managed_stack == NULL)
    return replacement_method;

  link_top_quick_frame = GSIZE_TO_POINTER (*((gsize *) (link_managed_stack + ${r.topQuickFrame})) & ~((gsize) 1));
  if (link_top_quick_frame == NULL || *link_top_quick_frame != replacement_method)
    return replacement_method;

  return NULL;
}

void
on_interpreter_do_call (GumInvocationContext * ic)
{
  gpointer method, replacement_method;

  method = gum_invocation_context_get_nth_argument (ic, 0);

  replacement_method = get_replacement_method (method);
  if (replacement_method != NULL)
    gum_invocation_context_replace_nth_argument (ic, 0, replacement_method);
}

gpointer
on_art_method_get_oat_quick_method_header (gpointer method,
                                           gpointer pc)
{
  if (is_replacement_method (method))
    return NULL;

  return get_oat_quick_method_header_impl (method, pc);
}

void
on_art_method_pretty_method (GumInvocationContext * ic)
{
  const guint this_arg_index = ${Process.arch==="arm64"?0:1};
  gpointer method;

  method = gum_invocation_context_get_nth_argument (ic, this_arg_index);
  if (method == NULL)
    gum_invocation_context_replace_nth_argument (ic, this_arg_index, last_seen_art_method);
  else
    last_seen_art_method = method;
}

void
on_leave_gc_concurrent_copying_copying_phase (GumInvocationContext * ic)
{
  GHashTableIter iter;
  gpointer hooked_method, replacement_method;

  g_mutex_lock (&lock);

  g_hash_table_iter_init (&iter, methods);
  while (g_hash_table_iter_next (&iter, &hooked_method, &replacement_method))
    *((uint32_t *) replacement_method) = *((uint32_t *) hooked_method);

  g_mutex_unlock (&lock);
}
`,s=8,i=E,c=E,a=E,d=Memory.alloc(s+i+c+a),f=d.add(s),p=f.add(i),u=p.add(c),m=t.find(E===4?"_ZN3art9ArtMethod23GetOatQuickMethodHeaderEj":"_ZN3art9ArtMethod23GetOatQuickMethodHeaderEm"),h=new CModule(o,{lock:d,methods:f,replacements:p,last_seen_art_method:u,get_oat_quick_method_header_impl:m??ptr("0xdeadbeef")}),_={exceptions:"propagate",scheduling:"exclusive"};return{handle:h,replacedMethods:{isReplacement:new NativeFunction(h.is_replacement_method,"bool",["pointer"],_),get:new NativeFunction(h.get_replacement_method,"pointer",["pointer"],_),set:new NativeFunction(h.set_replacement_method,"void",["pointer","pointer"],_),synchronize:new NativeFunction(h.synchronize_replacement_methods,"void",["uint","pointer","pointer"],_),delete:new NativeFunction(h.delete_replacement_method,"void",["pointer"],_),translate:new NativeFunction(h.translate_method,"pointer",["pointer"],_),findReplacementFromQuickCode:h.find_replacement_method_from_quick_code},getOatQuickMethodHeaderImpl:m,hooks:{Interpreter:{doCall:h.on_interpreter_do_call},ArtMethod:{getOatQuickMethodHeader:h.on_art_method_get_oat_quick_method_header,prettyMethod:h.on_art_method_pretty_method},Gc:{copyingPhase:{onLeave:h.on_leave_gc_concurrent_copying_copying_phase},runFlip:{onEnter:h.on_leave_gc_concurrent_copying_copying_phase}}}}}function fl(t){ro||(ro=!0,pl(t),hl(),ml(),_l())}function pl(t){let e=G();[e.artQuickGenericJniTrampoline,e.artQuickToInterpreterBridge,e.artQuickResolutionTrampoline].forEach(r=>{Memory.protect(r,32,"rwx");let o=new Ht(r);o.activate(t),vo.push(o)})}function hl(){let t=G(),e=te(),{isApiLevel34OrApexEquivalent:n}=t,r;if(e<=22)r=/^_ZN3art11interpreter6DoCallILb[0-1]ELb[0-1]EEEbPNS_6mirror9ArtMethodEPNS_6ThreadERNS_11ShadowFrameEPKNS_11InstructionEtPNS_6JValueE$/;else if(e<=33&&!n)r=/^_ZN3art11interpreter6DoCallILb[0-1]ELb[0-1]EEEbPNS_9ArtMethodEPNS_6ThreadERNS_11ShadowFrameEPKNS_11InstructionEtPNS_6JValueE$/;else if(n)r=/^_ZN3art11interpreter6DoCallILb[0-1]EEEbPNS_9ArtMethodEPNS_6ThreadERNS_11ShadowFrameEPKNS_11InstructionEtbPNS_6JValueE$/;else throw new Error("Unable to find method invocation in ART; please file a bug");let o=t.module,s=[...o.enumerateExports(),...o.enumerateSymbols()].filter(i=>r.test(i.name));if(s.length===0)throw new Error("Unable to find method invocation in ART; please file a bug");for(let i of s)Interceptor.attach(i.address,oe.hooks.Interpreter.doCall)}function ml(){let t=G(),n=t.module.findSymbolByName("_ZN3art2gc4Heap22CollectGarbageInternalENS0_9collector6GcTypeENS0_7GcCauseEbj");if(n===null)return;let{artNterpEntryPoint:r,artQuickToInterpreterBridge:o}=t,s=ge(t.vm).offset.quickCode;Interceptor.attach(n,{onLeave(){oe.replacedMethods.synchronize(s,r,o)}})}function _l(){let t=[["_ZN3art11ClassLinker26VisiblyInitializedCallback22MarkVisiblyInitializedEPNS_6ThreadE","e90340f8 : ff0ff0ff"],["_ZN3art11ClassLinker26VisiblyInitializedCallback29AdjustThreadVisibilityCounterEPNS_6ThreadEl","7f0f00f9 : 1ffcffff"]],e=G(),n=e.module;for(let[r,o]of t){let s=n.findSymbolByName(r);if(s===null)continue;let i=Memory.scanSync(s,8192,o);if(i.length===0)return;let{artNterpEntryPoint:c,artQuickToInterpreterBridge:a}=e,l=ge(e.vm).offset.quickCode;Interceptor.attach(i[0].address,function(){oe.replacedMethods.synchronize(l,c,a)});return}}function gl(t){if(no)return;if(no=!0,!bl()){let{getOatQuickMethodHeaderImpl:s}=oe;if(s===null)return;try{Interceptor.replace(s,oe.hooks.ArtMethod.getOatQuickMethodHeader)}catch{}}let e=te(),n=null,r=G();e>28?n=r.find("_ZN3art2gc9collector17ConcurrentCopying12CopyingPhaseEv"):e>22&&(n=r.find("_ZN3art2gc9collector17ConcurrentCopying12MarkingPhaseEv")),n!==null&&Interceptor.attach(n,oe.hooks.Gc.copyingPhase);let o=null;o=r.find("_ZN3art6Thread15RunFlipFunctionEPS0_"),o===null&&(o=r.find("_ZN3art6Thread15RunFlipFunctionEPS0_b")),o!==null&&Interceptor.attach(o,oe.hooks.Gc.runFlip)}var yl={arm:{signatures:[{pattern:["b0 68","01 30","0c d0","1b 98",":","c0 ff","c0 ff","00 ff","00 2f"],validateMatch:Fn},{pattern:["d8 f8 08 00","01 30","0c d0","1b 98",":","f0 ff ff 0f","ff ff","00 ff","00 2f"],validateMatch:Fn},{pattern:["b0 68","01 30","40 f0 c3 80","00 25",":","c0 ff","c0 ff","c0 fb 00 d0","ff f8"],validateMatch:Fn}],instrument:El},arm64:{signatures:[{pattern:["0a 40 b9","1f 05 00 31","40 01 00 54","88 39 00 f0",":","fc ff ff","1f fc ff ff","1f 00 00 ff","00 00 00 9f"],offset:1,validateMatch:Dn},{pattern:["0a 40 b9","1f 05 00 31","40 01 00 54","00 0e 40 f9",":","fc ff ff","1f fc ff ff","1f 00 00 ff","00 fc ff ff"],offset:1,validateMatch:Dn},{pattern:["0a 40 b9","1f 05 00 31","01 34 00 54","e0 03 1f aa",":","fc ff ff","1f fc ff ff","1f 00 00 ff","e0 ff ff ff"],offset:1,validateMatch:Dn}],instrument:Sl}};function Fn({address:t,size:e}){let n=Instruction.parse(t.or(1)),[r,o]=n.operands,s=o.value.base,i=r.value,c=Instruction.parse(n.next.add(2)),a=ptr(c.operands[0].value),l=c.address.add(c.size),d,f;return c.mnemonic==="beq"?(d=l,f=a):(d=a,f=l),xe(d.or(1),p,{limit:3});function p(u){let{mnemonic:m}=u;if(!(m==="ldr"||m==="ldr.w"))return null;let{base:h,disp:_}=u.operands[1].value;return h===s&&_===20?{methodReg:s,scratchReg:i,target:{whenTrue:a,whenRegularMethod:d,whenRuntimeMethod:f}}:null}}function Dn({address:t,size:e}){let[n,r]=Instruction.parse(t).operands,o=r.value.base,s="x"+n.value.substring(1),i=Instruction.parse(t.add(8)),c=ptr(i.operands[0].value),a=t.add(12),l,d;return i.mnemonic==="b.eq"?(l=a,d=c):(l=c,d=a),xe(l,f,{limit:3});function f(p){if(p.mnemonic!=="ldr")return null;let{base:u,disp:m}=p.operands[1].value;return u===o&&m===24?{methodReg:o,scratchReg:s,target:{whenTrue:c,whenRegularMethod:l,whenRuntimeMethod:d}}:null}}function bl(){if(te()<31)return!1;let t=yl[Process.arch];if(t===void 0)return!1;let e=t.signatures.map(({pattern:r,offset:o=0,validateMatch:s=vl})=>({pattern:new MatchPattern(r.join("")),offset:o,validateMatch:s})),n=[];for(let{base:r,size:o}of G().module.enumerateRanges("--x"))for(let{pattern:s,offset:i,validateMatch:c}of e){let a=Memory.scanSync(r,o,s).map(({address:l,size:d})=>({address:l.sub(i),size:d+i})).filter(l=>{let d=c(l);return d===null?!1:(l.validationResult=d,!0)});n.push(...a)}return n.length===0?!1:(n.forEach(t.instrument),!0)}function vl(){return{}}var $t=class{constructor(e,n,r){this.address=e,this.size=n,this.originalCode=e.readByteArray(n),this.trampoline=r}revert(){Memory.patchCode(this.address,this.size,e=>{e.writeByteArray(this.originalCode)})}};function El({address:t,size:e,validationResult:n}){let{methodReg:r,target:o}=n,s=Memory.alloc(Process.pageSize),i=e;Memory.patchCode(s,256,c=>{let a=new ThumbWriter(c,{pc:s}),l=new ThumbRelocator(t,a);for(let m=0;m!==2;m++)l.readOne();l.writeAll(),l.readOne(),l.skipOne(),a.putBCondLabel("eq","runtime_or_replacement_method");let d=[45,237,16,10];a.putBytes(d);let f=["r0","r1","r2","r3"];a.putPushRegs(f),a.putCallAddressWithArguments(oe.replacedMethods.isReplacement,[r]),a.putCmpRegImm("r0",0),a.putPopRegs(f);let p=[189,236,16,10];a.putBytes(p),a.putBCondLabel("ne","runtime_or_replacement_method"),a.putBLabel("regular_method"),l.readOne();let u=l.input.address.equals(o.whenRegularMethod);for(a.putLabel(u?"regular_method":"runtime_or_replacement_method"),l.writeOne();i<10;){let m=l.readOne();if(m===0){i=10;break}i=m}l.writeAll(),a.putBranchAddress(t.add(i+1)),a.putLabel(u?"runtime_or_replacement_method":"regular_method"),a.putBranchAddress(o.whenTrue),a.flush()}),Yn.push(new $t(t,i,s)),Memory.patchCode(t,i,c=>{let a=new ThumbWriter(c,{pc:t});a.putLdrRegAddress("pc",s.or(1)),a.flush()})}function Sl({address:t,size:e,validationResult:n}){let{methodReg:r,scratchReg:o,target:s}=n,i=Memory.alloc(Process.pageSize);Memory.patchCode(i,256,c=>{let a=new Arm64Writer(c,{pc:i}),l=new Arm64Relocator(t,a);for(let m=0;m!==2;m++)l.readOne();l.writeAll(),l.readOne(),l.skipOne(),a.putBCondLabel("eq","runtime_or_replacement_method");let d=["d0","d1","d2","d3","d4","d5","d6","d7","x0","x1","x2","x3","x4","x5","x6","x7","x8","x9","x10","x11","x12","x13","x14","x15","x16","x17"],f=d.length;for(let m=0;m!==f;m+=2)a.putPushRegReg(d[m],d[m+1]);a.putCallAddressWithArguments(oe.replacedMethods.isReplacement,[r]),a.putCmpRegReg("x0","xzr");for(let m=f-2;m>=0;m-=2)a.putPopRegReg(d[m],d[m+1]);a.putBCondLabel("ne","runtime_or_replacement_method"),a.putBLabel("regular_method"),l.readOne();let p=l.input,u=p.address.equals(s.whenRegularMethod);a.putLabel(u?"regular_method":"runtime_or_replacement_method"),l.writeOne(),a.putBranchAddress(p.next),a.putLabel(u?"runtime_or_replacement_method":"regular_method"),a.putBranchAddress(s.whenTrue),a.flush()}),Yn.push(new $t(t,e,i)),Memory.patchCode(t,e,c=>{let a=new Arm64Writer(c,{pc:t});a.putLdrRegAddress(o,i),a.putBrReg(o),a.flush()})}function wl(t){return new bo(t)}function Il(t){return oe.replacedMethods.translate(t)}function or(t,e={}){let{limit:n=16}=e,r=t.getEnv();return mt===null&&(mt=Al(t,r)),mt.backtrace(r,n)}function Al(t,e){let n=G(),r=Memory.alloc(Process.pointerSize),o=new CModule(`
#include <glib.h>
#include <stdbool.h>
#include <string.h>
#include <gum/gumtls.h>
#include <json-glib/json-glib.h>

typedef struct _ArtBacktrace ArtBacktrace;
typedef struct _ArtStackFrame ArtStackFrame;

typedef struct _ArtStackVisitor ArtStackVisitor;
typedef struct _ArtStackVisitorVTable ArtStackVisitorVTable;

typedef struct _ArtClass ArtClass;
typedef struct _ArtMethod ArtMethod;
typedef struct _ArtThread ArtThread;
typedef struct _ArtContext ArtContext;

typedef struct _JNIEnv JNIEnv;

typedef struct _StdString StdString;
typedef struct _StdTinyString StdTinyString;
typedef struct _StdLargeString StdLargeString;

typedef enum {
  STACK_WALK_INCLUDE_INLINED_FRAMES,
  STACK_WALK_SKIP_INLINED_FRAMES,
} StackWalkKind;

struct _StdTinyString
{
  guint8 unused;
  gchar data[(3 * sizeof (gpointer)) - 1];
};

struct _StdLargeString
{
  gsize capacity;
  gsize size;
  gchar * data;
};

struct _StdString
{
  union
  {
    guint8 flags;
    StdTinyString tiny;
    StdLargeString large;
  };
};

struct _ArtBacktrace
{
  GChecksum * id;
  GArray * frames;
  gchar * frames_json;
};

struct _ArtStackFrame
{
  ArtMethod * method;
  gsize dexpc;
  StdString description;
};

struct _ArtStackVisitorVTable
{
  void (* unused1) (void);
  void (* unused2) (void);
  bool (* visit) (ArtStackVisitor * visitor);
};

struct _ArtStackVisitor
{
  ArtStackVisitorVTable * vtable;

  guint8 padding[512];

  ArtStackVisitorVTable vtable_storage;

  ArtBacktrace * backtrace;
};

struct _ArtMethod
{
  guint32 declaring_class;
  guint32 access_flags;
};

extern GumTlsKey current_backtrace;

extern void (* perform_art_thread_state_transition) (JNIEnv * env);

extern ArtContext * art_make_context (ArtThread * thread);

extern void art_stack_visitor_init (ArtStackVisitor * visitor, ArtThread * thread, void * context, StackWalkKind walk_kind,
    size_t num_frames, bool check_suspended);
extern void art_stack_visitor_walk_stack (ArtStackVisitor * visitor, bool include_transitions);
extern ArtMethod * art_stack_visitor_get_method (ArtStackVisitor * visitor);
extern void art_stack_visitor_describe_location (StdString * description, ArtStackVisitor * visitor);
extern ArtMethod * translate_method (ArtMethod * method);
extern void translate_location (ArtMethod * method, guint32 pc, const gchar ** source_file, gint32 * line_number);
extern void get_class_location (StdString * result, ArtClass * klass);
extern void cxx_delete (void * mem);
extern unsigned long strtoul (const char * str, char ** endptr, int base);

static bool visit_frame (ArtStackVisitor * visitor);
static void art_stack_frame_destroy (ArtStackFrame * frame);

static void append_jni_type_name (GString * s, const gchar * name, gsize length);

static void std_string_destroy (StdString * str);
static gchar * std_string_get_data (StdString * str);

void
init (void)
{
  current_backtrace = gum_tls_key_new ();
}

void
finalize (void)
{
  gum_tls_key_free (current_backtrace);
}

ArtBacktrace *
_create (JNIEnv * env,
         guint limit)
{
  ArtBacktrace * bt;

  bt = g_new (ArtBacktrace, 1);
  bt->id = g_checksum_new (G_CHECKSUM_SHA1);
  bt->frames = (limit != 0)
      ? g_array_sized_new (FALSE, FALSE, sizeof (ArtStackFrame), limit)
      : g_array_new (FALSE, FALSE, sizeof (ArtStackFrame));
  g_array_set_clear_func (bt->frames, (GDestroyNotify) art_stack_frame_destroy);
  bt->frames_json = NULL;

  gum_tls_key_set_value (current_backtrace, bt);

  perform_art_thread_state_transition (env);

  gum_tls_key_set_value (current_backtrace, NULL);

  return bt;
}

void
_on_thread_state_transition_complete (ArtThread * thread)
{
  ArtContext * context;
  ArtStackVisitor visitor = {
    .vtable_storage = {
      .visit = visit_frame,
    },
  };

  context = art_make_context (thread);

  art_stack_visitor_init (&visitor, thread, context, STACK_WALK_SKIP_INLINED_FRAMES, 0, true);
  visitor.vtable = &visitor.vtable_storage;
  visitor.backtrace = gum_tls_key_get_value (current_backtrace);

  art_stack_visitor_walk_stack (&visitor, false);

  cxx_delete (context);
}

static bool
visit_frame (ArtStackVisitor * visitor)
{
  ArtBacktrace * bt = visitor->backtrace;
  ArtStackFrame frame;
  const gchar * description, * dexpc_part;

  frame.method = art_stack_visitor_get_method (visitor);

  art_stack_visitor_describe_location (&frame.description, visitor);

  description = std_string_get_data (&frame.description);
  if (strstr (description, " '<") != NULL)
    goto skip;

  dexpc_part = strstr (description, " at dex PC 0x");
  if (dexpc_part == NULL)
    goto skip;
  frame.dexpc = strtoul (dexpc_part + 13, NULL, 16);

  g_array_append_val (bt->frames, frame);

  g_checksum_update (bt->id, (guchar *) &frame.method, sizeof (frame.method));
  g_checksum_update (bt->id, (guchar *) &frame.dexpc, sizeof (frame.dexpc));

  return true;

skip:
  std_string_destroy (&frame.description);
  return true;
}

static void
art_stack_frame_destroy (ArtStackFrame * frame)
{
  std_string_destroy (&frame->description);
}

void
_destroy (ArtBacktrace * backtrace)
{
  g_free (backtrace->frames_json);
  g_array_free (backtrace->frames, TRUE);
  g_checksum_free (backtrace->id);
  g_free (backtrace);
}

const gchar *
_get_id (ArtBacktrace * backtrace)
{
  return g_checksum_get_string (backtrace->id);
}

const gchar *
_get_frames (ArtBacktrace * backtrace)
{
  GArray * frames = backtrace->frames;
  JsonBuilder * b;
  guint i;
  JsonNode * root;

  if (backtrace->frames_json != NULL)
    return backtrace->frames_json;

  b = json_builder_new_immutable ();

  json_builder_begin_array (b);

  for (i = 0; i != frames->len; i++)
  {
    ArtStackFrame * frame = &g_array_index (frames, ArtStackFrame, i);
    gchar * description, * ret_type, * paren_open, * paren_close, * arg_types, * token, * method_name, * class_name;
    GString * signature;
    gchar * cursor;
    ArtMethod * translated_method;
    StdString location;
    gsize dexpc;
    const gchar * source_file;
    gint32 line_number;

    description = std_string_get_data (&frame->description);

    ret_type = strchr (description, '\\'') + 1;

    paren_open = strchr (ret_type, '(');
    paren_close = strchr (paren_open, ')');
    *paren_open = '\\0';
    *paren_close = '\\0';

    arg_types = paren_open + 1;

    token = strrchr (ret_type, '.');
    *token = '\\0';

    method_name = token + 1;

    token = strrchr (ret_type, ' ');
    *token = '\\0';

    class_name = token + 1;

    signature = g_string_sized_new (128);

    append_jni_type_name (signature, class_name, method_name - class_name - 1);
    g_string_append_c (signature, ',');
    g_string_append (signature, method_name);
    g_string_append (signature, ",(");

    if (arg_types != paren_close)
    {
      for (cursor = arg_types; cursor != NULL;)
      {
        gsize length;
        gchar * next;

        token = strstr (cursor, ", ");
        if (token != NULL)
        {
          length = token - cursor;
          next = token + 2;
        }
        else
        {
          length = paren_close - cursor;
          next = NULL;
        }

        append_jni_type_name (signature, cursor, length);

        cursor = next;
      }
    }

    g_string_append_c (signature, ')');

    append_jni_type_name (signature, ret_type, class_name - ret_type - 1);

    translated_method = translate_method (frame->method);
    dexpc = (translated_method == frame->method) ? frame->dexpc : 0;

    get_class_location (&location, GSIZE_TO_POINTER (translated_method->declaring_class));

    translate_location (translated_method, dexpc, &source_file, &line_number);

    json_builder_begin_object (b);

    json_builder_set_member_name (b, "signature");
    json_builder_add_string_value (b, signature->str);

    json_builder_set_member_name (b, "origin");
    json_builder_add_string_value (b, std_string_get_data (&location));

    json_builder_set_member_name (b, "className");
    json_builder_add_string_value (b, class_name);

    json_builder_set_member_name (b, "methodName");
    json_builder_add_string_value (b, method_name);

    json_builder_set_member_name (b, "methodFlags");
    json_builder_add_int_value (b, translated_method->access_flags);

    json_builder_set_member_name (b, "fileName");
    json_builder_add_string_value (b, source_file);

    json_builder_set_member_name (b, "lineNumber");
    json_builder_add_int_value (b, line_number);

    json_builder_end_object (b);

    std_string_destroy (&location);
    g_string_free (signature, TRUE);
  }

  json_builder_end_array (b);

  root = json_builder_get_root (b);
  backtrace->frames_json = json_to_string (root, FALSE);
  json_node_unref (root);

  return backtrace->frames_json;
}

static void
append_jni_type_name (GString * s,
                      const gchar * name,
                      gsize length)
{
  gchar shorty = '\\0';
  gsize i;

  switch (name[0])
  {
    case 'b':
      if (strncmp (name, "boolean", length) == 0)
        shorty = 'Z';
      else if (strncmp (name, "byte", length) == 0)
        shorty = 'B';
      break;
    case 'c':
      if (strncmp (name, "char", length) == 0)
        shorty = 'C';
      break;
    case 'd':
      if (strncmp (name, "double", length) == 0)
        shorty = 'D';
      break;
    case 'f':
      if (strncmp (name, "float", length) == 0)
        shorty = 'F';
      break;
    case 'i':
      if (strncmp (name, "int", length) == 0)
        shorty = 'I';
      break;
    case 'l':
      if (strncmp (name, "long", length) == 0)
        shorty = 'J';
      break;
    case 's':
      if (strncmp (name, "short", length) == 0)
        shorty = 'S';
      break;
    case 'v':
      if (strncmp (name, "void", length) == 0)
        shorty = 'V';
      break;
  }

  if (shorty != '\\0')
  {
    g_string_append_c (s, shorty);

    return;
  }

  if (length > 2 && name[length - 2] == '[' && name[length - 1] == ']')
  {
    g_string_append_c (s, '[');
    append_jni_type_name (s, name, length - 2);

    return;
  }

  g_string_append_c (s, 'L');

  for (i = 0; i != length; i++)
  {
    gchar ch = name[i];
    if (ch != '.')
      g_string_append_c (s, ch);
    else
      g_string_append_c (s, '/');
  }

  g_string_append_c (s, ';');
}

static void
std_string_destroy (StdString * str)
{
  bool is_large = (str->flags & 1) != 0;
  if (is_large)
    cxx_delete (str->large.data);
}

static gchar *
std_string_get_data (StdString * str)
{
  bool is_large = (str->flags & 1) != 0;
  return is_large ? str->large.data : str->tiny.data;
}
`,{current_backtrace:Memory.alloc(Process.pointerSize),perform_art_thread_state_transition:r,art_make_context:n["art::Thread::GetLongJumpContext"]??n["art::Context::Create"],art_stack_visitor_init:n["art::StackVisitor::StackVisitor"],art_stack_visitor_walk_stack:n["art::StackVisitor::WalkStack"],art_stack_visitor_get_method:n["art::StackVisitor::GetMethod"],art_stack_visitor_describe_location:n["art::StackVisitor::DescribeLocation"],translate_method:oe.replacedMethods.translate,translate_location:n["art::Monitor::TranslateLocation"],get_class_location:n["art::mirror::Class::GetLocation"],cxx_delete:n.$delete,strtoul:Process.getModuleByName("libc.so").getExportByName("strtoul")}),s=new NativeFunction(o._create,"pointer",["pointer","uint"],K),i=new NativeFunction(o._destroy,"void",["pointer"],K),c={exceptions:"propagate",scheduling:"exclusive"},a=new NativeFunction(o._get_id,"pointer",["pointer"],c),l=new NativeFunction(o._get_frames,"pointer",["pointer"],c),d=Io(t,e,o._on_thread_state_transition_complete);o._performData=d,r.writePointer(d),o.backtrace=(p,u)=>{let m=s(p,u),h=new $n(m);return Script.bindWeak(h,f.bind(null,m)),h};function f(p){i(p)}return o.getId=p=>a(p).readUtf8String(),o.getFrames=p=>JSON.parse(l(p).readUtf8String()),o}var $n=class{constructor(e){this.handle=e}get id(){return mt.getId(this.handle)}get frames(){return mt.getFrames(this.handle)}};function sr(){Jt.forEach(t=>{t.vtablePtr.writePointer(t.vtable),t.vtableCountPtr.writeS32(t.vtableCount)}),Jt.clear();for(let t of vo.splice(0))t.deactivate();for(let t of Yn.splice(0))t.revert()}function ir(t){return So(t,"art::jni::JniIdManager::DecodeMethodId")}function lo(t){return So(t,"art::jni::JniIdManager::DecodeFieldId")}function So(t,e){let n=G(),r=go(n).offset,o=r.jniIdManager,s=r.jniIdsIndirection;if(o!==null&&s!==null){let i=n.artRuntime;if(i.add(s).readInt()!==Qa){let a=i.add(o).readPointer();return n[e](a,t)}}return t}var Nl={ia32:Cl,x64:Tl,arm:Ll,arm64:Ml};function Cl(t,e,n,r,o){let s=tt(o).offset,i=ge(o).offset,c;return Memory.patchCode(t,128,a=>{let l=new X86Writer(a,{pc:t}),d=new X86Relocator(e,l),f=[15,174,4,36],p=[15,174,12,36];l.putPushax(),l.putMovRegReg("ebp","esp"),l.putAndRegU32("esp",4294967280),l.putSubRegImm("esp",512),l.putBytes(f),l.putMovRegFsU32Ptr("ebx",s.self),l.putCallAddressWithAlignedArguments(oe.replacedMethods.findReplacementFromQuickCode,["eax","ebx"]),l.putTestRegReg("eax","eax"),l.putJccShortLabel("je","restore_registers","no-hint"),l.putMovRegOffsetPtrReg("ebp",28,"eax"),l.putLabel("restore_registers"),l.putBytes(p),l.putMovRegReg("esp","ebp"),l.putPopax(),l.putJccShortLabel("jne","invoke_replacement","no-hint");do c=d.readOne();while(c<n&&!d.eoi);d.writeAll(),d.eoi||l.putJmpAddress(e.add(c)),l.putLabel("invoke_replacement"),l.putJmpRegOffsetPtr("eax",i.quickCode),l.flush()}),c}function Tl(t,e,n,r,o){let s=tt(o).offset,i=ge(o).offset,c;return Memory.patchCode(t,256,a=>{let l=new X86Writer(a,{pc:t}),d=new X86Relocator(e,l),f=[15,174,4,36],p=[15,174,12,36];l.putPushax(),l.putMovRegReg("rbp","rsp"),l.putAndRegU32("rsp",4294967280),l.putSubRegImm("rsp",512),l.putBytes(f),l.putMovRegGsU32Ptr("rbx",s.self),l.putCallAddressWithAlignedArguments(oe.replacedMethods.findReplacementFromQuickCode,["rdi","rbx"]),l.putTestRegReg("rax","rax"),l.putJccShortLabel("je","restore_registers","no-hint"),l.putMovRegOffsetPtrReg("rbp",64,"rax"),l.putLabel("restore_registers"),l.putBytes(p),l.putMovRegReg("rsp","rbp"),l.putPopax(),l.putJccShortLabel("jne","invoke_replacement","no-hint");do c=d.readOne();while(c<n&&!d.eoi);d.writeAll(),d.eoi||l.putJmpAddress(e.add(c)),l.putLabel("invoke_replacement"),l.putJmpRegOffsetPtr("rdi",i.quickCode),l.flush()}),c}function Ll(t,e,n,r,o){let s=ge(o).offset,i=e.and(Kn),c;return Memory.patchCode(t,128,a=>{let l=new ThumbWriter(a,{pc:t}),d=new ThumbRelocator(i,l),f=[45,237,16,10],p=[189,236,16,10];l.putPushRegs(["r1","r2","r3","r5","r6","r7","r8","r10","r11","lr"]),l.putBytes(f),l.putSubRegRegImm("sp","sp",8),l.putStrRegRegOffset("r0","sp",0),l.putCallAddressWithArguments(oe.replacedMethods.findReplacementFromQuickCode,["r0","r9"]),l.putCmpRegImm("r0",0),l.putBCondLabel("eq","restore_registers"),l.putStrRegRegOffset("r0","sp",0),l.putLabel("restore_registers"),l.putLdrRegRegOffset("r0","sp",0),l.putAddRegRegImm("sp","sp",8),l.putBytes(p),l.putPopRegs(["lr","r11","r10","r8","r7","r6","r5","r3","r2","r1"]),l.putBCondLabel("ne","invoke_replacement");do c=d.readOne();while(c<n&&!d.eoi);d.writeAll(),d.eoi||l.putLdrRegAddress("pc",e.add(c)),l.putLabel("invoke_replacement"),l.putLdrRegRegOffset("pc","r0",s.quickCode),l.flush()}),c}function Ml(t,e,n,{availableScratchRegs:r},o){let s=ge(o).offset,i;return Memory.patchCode(t,256,c=>{let a=new Arm64Writer(c,{pc:t}),l=new Arm64Relocator(e,a);a.putPushRegReg("d0","d1"),a.putPushRegReg("d2","d3"),a.putPushRegReg("d4","d5"),a.putPushRegReg("d6","d7"),a.putPushRegReg("x1","x2"),a.putPushRegReg("x3","x4"),a.putPushRegReg("x5","x6"),a.putPushRegReg("x7","x20"),a.putPushRegReg("x21","x22"),a.putPushRegReg("x23","x24"),a.putPushRegReg("x25","x26"),a.putPushRegReg("x27","x28"),a.putPushRegReg("x29","lr"),a.putSubRegRegImm("sp","sp",16),a.putStrRegRegOffset("x0","sp",0),a.putCallAddressWithArguments(oe.replacedMethods.findReplacementFromQuickCode,["x0","x19"]),a.putCmpRegReg("x0","xzr"),a.putBCondLabel("eq","restore_registers"),a.putStrRegRegOffset("x0","sp",0),a.putLabel("restore_registers"),a.putLdrRegRegOffset("x0","sp",0),a.putAddRegRegImm("sp","sp",16),a.putPopRegReg("x29","lr"),a.putPopRegReg("x27","x28"),a.putPopRegReg("x25","x26"),a.putPopRegReg("x23","x24"),a.putPopRegReg("x21","x22"),a.putPopRegReg("x7","x20"),a.putPopRegReg("x5","x6"),a.putPopRegReg("x3","x4"),a.putPopRegReg("x1","x2"),a.putPopRegReg("d6","d7"),a.putPopRegReg("d4","d5"),a.putPopRegReg("d2","d3"),a.putPopRegReg("d0","d1"),a.putBCondLabel("ne","invoke_replacement");do i=l.readOne();while(i<n&&!l.eoi);if(l.writeAll(),!l.eoi){let d=Array.from(r)[0];a.putLdrRegAddress(d,e.add(i)),a.putBrReg(d)}a.putLabel("invoke_replacement"),a.putLdrRegRegOffset("x16","x0",s.quickCode),a.putBrReg("x16"),a.flush()}),i}var kl={ia32:uo,x64:uo,arm:xl,arm64:Ol};function uo(t,e,n){Memory.patchCode(t,16,r=>{let o=new X86Writer(r,{pc:t});o.putJmpAddress(e),o.flush()})}function xl(t,e,n){let r=t.and(Kn);Memory.patchCode(r,16,o=>{let s=new ThumbWriter(o,{pc:r});s.putLdrRegAddress("pc",e.or(1)),s.flush()})}function Ol(t,e,n){Memory.patchCode(t,16,r=>{let o=new Arm64Writer(r,{pc:t});n===16?o.putLdrRegAddress("x16",e):o.putAdrpRegAddress("x16",e),o.putBrReg("x16"),o.flush()})}var Pl={ia32:5,x64:16,arm:8,arm64:16},Ht=class{constructor(e){this.quickCode=e,this.quickCodeAddress=Process.arch==="arm"?e.and(Kn):e,this.redirectSize=0,this.trampoline=null,this.overwrittenPrologue=null,this.overwrittenPrologueLength=0}_canRelocateCode(e,n){let r=Gn[Process.arch],o=ll[Process.arch],{quickCodeAddress:s}=this,i=new r(s),c=new o(s,i),a;if(Process.arch==="arm64"){let l=new Set(["x16","x17"]);do{let d=c.readOne(),f=new Set(l),{read:p,written:u}=c.input.regsAccessed;for(let m of[p,u])for(let h of m){let _;h.startsWith("w")?_="x"+h.substring(1):_=h,f.delete(_)}if(f.size===0)break;a=d,l=f}while(a<e&&!c.eoi);n.availableScratchRegs=l}else do a=c.readOne();while(a<e&&!c.eoi);return a>=e}_allocateTrampoline(){Ut===null&&(Ut=pn(E===4?128:256));let e=Pl[Process.arch],n,r,o=1,s={};if(E===4||this._canRelocateCode(e,s))n=e,r={};else{let i;Process.arch==="x64"?(n=5,i=Ya):Process.arch==="arm64"&&(n=8,i=Xa,o=4096),r={near:this.quickCodeAddress,maxDistance:i}}return this.redirectSize=n,this.trampoline=Ut.allocateSlice(r,o),s}_destroyTrampoline(){Ut.freeSlice(this.trampoline)}activate(e){let n=this._allocateTrampoline(),{trampoline:r,quickCode:o,redirectSize:s}=this,i=Nl[Process.arch],c=i(r,o,s,n,e);this.overwrittenPrologueLength=c,this.overwrittenPrologue=Memory.dup(this.quickCodeAddress,c);let a=kl[Process.arch];a(o,r,s)}deactivate(){let{quickCodeAddress:e,overwrittenPrologueLength:n}=this,r=Gn[Process.arch];Memory.patchCode(e,n,o=>{let s=new r(o,{pc:e}),{overwrittenPrologue:i}=this;s.putBytes(i.readByteArray(n)),s.flush()}),this._destroyTrampoline()}};function jl(t){let e=G(),{module:n,artClassLinker:r}=e;return t.equals(r.quickGenericJniTrampoline)||t.equals(r.quickToInterpreterBridgeTrampoline)||t.equals(r.quickResolutionTrampoline)||t.equals(r.quickImtConflictTrampoline)||t.compare(n.base)>=0&&t.compare(n.base.add(n.size))<0}var Hn=class{constructor(e){let n=ir(e);this.methodId=n,this.originalMethod=null,this.hookedMethodId=n,this.replacementMethodId=null,this.interceptor=null}replace(e,n,r,o,s){let{kAccCompileDontBother:i,artNterpEntryPoint:c}=s;this.originalMethod=fo(this.methodId,o);let a=this.originalMethod.accessFlags;if((a&Ka)!==0&&Rl()){let u=this.originalMethod.jniCode;this.hookedMethodId=u.add(2*E).readPointer(),this.originalMethod=fo(this.hookedMethodId,o)}let{hookedMethodId:l}=this,d=Dl(l,o);this.replacementMethodId=d,Bt(d,{jniCode:e,accessFlags:(a&~($a|Ga|Yr)|Vt|i)>>>0,quickCode:s.artClassLinker.quickGenericJniTrampoline,interpreterCode:s.artInterpreterToCompiledCodeBridge},o);let f=mo|Za|Yr;(a&Vt)===0&&(f|=Ha),Bt(l,{accessFlags:(a&~f|i)>>>0},o);let p=this.originalMethod.quickCode;if(c!==null&&p.equals(c)&&Bt(l,{quickCode:s.artQuickToInterpreterBridge},o),!jl(p)){let u=new Ht(p);u.activate(o),this.interceptor=u}oe.replacedMethods.set(l,d),dl(l,o)}revert(e){let{hookedMethodId:n,interceptor:r}=this;Bt(n,this.originalMethod,e),oe.replacedMethods.delete(n),r!==null&&(r.deactivate(),this.interceptor=null)}resolveTarget(e,n,r,o){return this.hookedMethodId}};function Rl(){return te()<28}function fo(t,e){let r=ge(e).offset;return["jniCode","accessFlags","quickCode","interpreterCode"].reduce((o,s)=>{let i=r[s];if(i===void 0)return o;let c=t.add(i),a=s==="accessFlags"?Fa:Da;return o[s]=a.call(c),o},{})}function Bt(t,e,n){let o=ge(n).offset;Object.keys(e).forEach(s=>{let i=o[s];if(i===void 0)return;let c=t.add(i);(s==="accessFlags"?Ua:Ba).call(c,e[s])})}var Zn=class{constructor(e){this.methodId=e,this.originalMethod=null}replace(e,n,r,o,s){let{methodId:i}=this;this.originalMethod=Memory.dup(i,Mn);let c=r.reduce((p,u)=>p+u.size,0);n&&c++;let a=(i.add(Xr).readU32()|Vt)>>>0,l=c,d=0,f=c;i.add(Xr).writeU32(a),i.add(sc).writeU16(l),i.add(ic).writeU16(d),i.add(ac).writeU16(f),i.add(lc).writeU32(Fl(i)),s.dvmUseJNIBridge(i,e)}revert(e){Memory.copy(this.methodId,this.originalMethod,Mn)}resolveTarget(e,n,r,o){let s=r.handle.add(_o).readPointer(),i;if(n)i=o.dvmDecodeIndirectRef(s,e.$h);else{let p=e.$borrowClassHandle(r);i=o.dvmDecodeIndirectRef(s,p.value),p.unref(r)}let c;n?c=i.add(rc).readPointer():c=i;let a=c.toString(16),l=Jt.get(a);if(l===void 0){let p=c.add(nc),u=c.add(tc),m=p.readPointer(),h=u.readS32(),_=h*E,g=Memory.alloc(2*_);Memory.copy(g,m,_),p.writePointer(g),l={classObject:c,vtablePtr:p,vtableCountPtr:u,vtable:m,vtableCount:h,shadowVtable:g,shadowVtableCount:h,targetMethods:new Map},Jt.set(a,l)}let d=this.methodId.toString(16),f=l.targetMethods.get(d);if(f===void 0){f=Memory.dup(this.originalMethod,Mn);let p=l.shadowVtableCount++;l.shadowVtable.add(p*E).writePointer(f),f.add(oc).writeU16(p),l.vtableCountPtr.writeS32(l.shadowVtableCount),l.targetMethods.set(d,f)}return f}};function Fl(t){if(Process.arch!=="ia32")return eo;let e=t.add(cc).readPointer().readCString();if(e===null||e.length===0||e.length>65535)return eo;let n;switch(e[0]){case"V":n=dc;break;case"F":n=uc;break;case"D":n=fc;break;case"J":n=pc;break;case"Z":case"B":n=gc;break;case"C":n=_c;break;case"S":n=mc;break;default:n=hc;break}let r=0;for(let o=e.length-1;o>0;o--){let s=e[o];r+=s==="D"||s==="J"?2:1}return n<<yc|r}function Dl(t,e){let n=G();if(te()<23){let r=n["art::Thread::CurrentFromGdb"]();return n["art::mirror::Object::Clone"](t,r)}return Memory.dup(t,ge(e).size)}function ar(t,e,n){wo(t,e,Bn,n)}function cr(t,e){wo(t,e,Un)}function lr(t,e){let n=G();if(te()<26)throw new Error("This API is only available on Android >= 8.0");ve(t,e,r=>{n["art::Runtime::DeoptimizeBootImage"](n.artRuntime)})}function wo(t,e,n,r){let o=G();if(te()<24)throw new Error("This API is only available on Android >= 7.0");ve(t,e,s=>{if(te()<30){if(!o.isJdwpStarted()){let c=Ul(o);Cc.push(c)}o.isDebuggerActive()||o["art::Dbg::GoActive"]();let i=Memory.alloc(8+E);switch(i.writeU32(n),n){case Un:break;case Bn:i.add(8).writePointer(r);break;default:throw new Error("Unsupported deoptimization kind")}o["art::Dbg::RequestDeoptimization"](i),o["art::Dbg::ManageDeoptimization"]()}else{let i=o.artInstrumentation;if(i===null)throw new Error("Unable to find Instrumentation class in ART; please file a bug");let c=o["art::Instrumentation::EnableDeoptimization"];switch(c!==void 0&&(i.add(Sc().offset.deoptimizationEnabled).readU8()||c(i)),n){case Un:o["art::Instrumentation::DeoptimizeEverything"](i,Memory.allocUtf8String("frida"));break;case Bn:o["art::Instrumentation::Deoptimize"](i,r);break;default:throw new Error("Unsupported deoptimization kind")}}})}var qn=class{constructor(){let e=Process.getModuleByName("libart.so"),n=e.getExportByName("_ZN3art4JDWP12JdwpAdbState6AcceptEv"),r=e.getExportByName("_ZN3art4JDWP12JdwpAdbState15ReceiveClientFdEv"),o=po(),s=po();this._controlFd=o[0],this._clientFd=s[0];let i=null;i=Interceptor.attach(n,function(c){let a=c[0];Memory.scanSync(a.add(8252),256,"00 ff ff ff ff 00")[0].address.add(1).writeS32(o[1]),i.detach()}),Interceptor.replace(r,new NativeCallback(function(c){return Interceptor.revert(r),s[1]},"int",["pointer"])),Interceptor.flush(),this._handshakeRequest=this._performHandshake()}async _performHandshake(){let e=new UnixInputStream(this._clientFd,{autoClose:!1}),n=new UnixOutputStream(this._clientFd,{autoClose:!1}),r=[74,68,87,80,45,72,97,110,100,115,104,97,107,101];try{await n.writeAll(r),await e.readAll(r.length)}catch{}}};function Ul(t){let e=new qn;t["art::Dbg::SetJdwpAllowed"](1);let n=Bl();t["art::Dbg::ConfigureJdwp"](n);let r=t["art::InternalDebuggerControlCallback::StartDebugger"];return r!==void 0?r(NULL):t["art::Dbg::StartJdwp"](),e}function Bl(){let t=te()<28?2:3,e=0,n=t,r=!0,o=!1,s=e,i=8+gt+2,c=Memory.alloc(i);return c.writeU32(n).add(4).writeU8(r?1:0).add(1).writeU8(o?1:0).add(1).add(gt).writeU16(s),c}function po(){Pn===null&&(Pn=new NativeFunction(Process.getModuleByName("libc.so").getExportByName("socketpair"),"int",["int","int","int","pointer"]));let t=Memory.alloc(8);if(Pn(vc,Ec,0,t)===-1)throw new Error("Unable to create socketpair for JDWP");return[t.readS32(),t.add(4).readS32()]}function zl(t){let e=kc().offset,n=t.vm.add(e.globalsLock),r=t.vm.add(e.globals),o=t["art::IndirectReferenceTable::Add"],s=t["art::ReaderWriterMutex::ExclusiveLock"],i=t["art::ReaderWriterMutex::ExclusiveUnlock"],c=0;return function(a,l,d){s(n,l);try{return o(r,c,d)}finally{i(n,l)}}}function Vl(t){let e=t["art::Thread::DecodeJObject"];if(e===void 0)throw new Error("art::Thread::DecodeJObject is not available; please file a bug");return function(n,r,o){return e(r,o)}}var Jl={ia32:ho,x64:ho,arm:Gl,arm64:$l};function Io(t,e,n){let r=G(),o=e.handle.readPointer(),s,i=r.find("_ZN3art3JNIILb1EE14ExceptionClearEP7_JNIEnv");i!==null?s=i:s=o.add(Wt).readPointer();let c,a=r.find("_ZN3art3JNIILb1EE10FatalErrorEP7_JNIEnvPKc");a!==null?c=a:c=o.add(ec).readPointer();let l=Jl[Process.arch];if(l===void 0)throw new Error("Not yet implemented for "+Process.arch);let d=null,f=tt(t).offset,p=f.exception,u=new Set,m=f.isExceptionReportedToInstrumentation;m!==null&&u.add(m);let h=f.throwLocation;h!==null&&(u.add(h),u.add(h+E),u.add(h+2*E));let _=65536,g=Memory.alloc(_);return Memory.patchCode(g,_,v=>{d=l(v,g,s,c,p,u,n)}),d._code=g,d._callback=n,d}function ho(t,e,n,r,o,s,i){let c={},a=new Set,l=[n];for(;l.length>0;){let h=l.shift();if(Object.values(c).some(({begin:x,end:P})=>h.compare(x)>=0&&h.compare(P)<0))continue;let g=h.toString(),v={begin:h},A=null,C=!1;do{if(h.equals(r)){C=!0;break}let x=Instruction.parse(h);A=x;let P=c[x.address.toString()];if(P!==void 0){delete c[P.begin.toString()],c[g]=P,P.begin=v.begin,v=null;break}let k=null;switch(x.mnemonic){case"jmp":k=ptr(x.operands[0].value),C=!0;break;case"je":case"jg":case"jle":case"jne":case"js":k=ptr(x.operands[0].value);break;case"ret":C=!0;break}k!==null&&(a.add(k.toString()),l.push(k),l.sort((M,S)=>M.compare(S))),h=x.next}while(!C);v!==null&&(v.end=A.address.add(A.size),c[g]=v)}let d=Object.keys(c).map(h=>c[h]);d.sort((h,_)=>h.begin.compare(_.begin));let f=c[n.toString()];d.splice(d.indexOf(f),1),d.unshift(f);let p=new X86Writer(t,{pc:e}),u=!1,m=null;return d.forEach(h=>{let _=h.end.sub(h.begin).toInt32(),g=new X86Relocator(h.begin,p),v;for(;(v=g.readOne())!==0;){let A=g.input,{mnemonic:C}=A,x=A.address.toString();a.has(x)&&p.putLabel(x);let P=!0;switch(C){case"jmp":p.putJmpNearLabel(pe(A.operands[0])),P=!1;break;case"je":case"jg":case"jle":case"jne":case"js":p.putJccNearLabel(C,pe(A.operands[0]),"no-hint"),P=!1;break;case"mov":{let[k,M]=A.operands;if(k.type==="mem"&&M.type==="imm"){let S=k.value,T=S.disp;if(T===o&&M.value.valueOf()===0){if(m=S.base,p.putPushfx(),p.putPushax(),p.putMovRegReg("xbp","xsp"),E===4)p.putAndRegU32("esp",4294967280);else{let O=m!=="rdi"?"rdi":"rsi";p.putMovRegU64(O,uint64("0xfffffffffffffff0")),p.putAndRegReg("rsp",O)}p.putCallAddressWithAlignedArguments(i,[m]),p.putMovRegReg("xsp","xbp"),p.putPopax(),p.putPopfx(),u=!0,P=!1}else s.has(T)&&S.base===m&&(P=!1)}break}case"call":{let k=A.operands[0];k.type==="mem"&&k.value.disp===Wt&&(E===4?(p.putPopReg("eax"),p.putMovRegRegOffsetPtr("eax","eax",4),p.putPushReg("eax")):p.putMovRegRegOffsetPtr("rdi","rdi",8),p.putCallAddressWithArguments(i,[]),u=!0,P=!1);break}}if(P?g.writeAll():g.skipOne(),v===_)break}g.dispose()}),p.dispose(),u||dr(),new NativeFunction(e,"void",["pointer"],K)}function Gl(t,e,n,r,o,s,i){let c={},a=new Set,l=ptr(1).not(),d=[n];for(;d.length>0;){let g=d.shift();if(Object.values(c).some(({begin:T,end:O})=>g.compare(T)>=0&&g.compare(O)<0))continue;let A=g.and(l),C=A.toString(),x=g.and(1),P={begin:A},k=null,M=!1,S=0;do{if(g.equals(r)){M=!0;break}let T=Instruction.parse(g),{mnemonic:O}=T;k=T;let j=g.and(l).toString(),D=c[j];if(D!==void 0){delete c[D.begin.toString()],c[C]=D,D.begin=P.begin,P=null;break}let B=S===0,F=null;switch(O){case"b":F=ptr(T.operands[0].value),M=B;break;case"beq.w":case"beq":case"bne":case"bne.w":case"bgt":F=ptr(T.operands[0].value);break;case"cbz":case"cbnz":F=ptr(T.operands[1].value);break;case"pop.w":B&&(M=T.operands.filter(V=>V.value==="pc").length===1);break}switch(O){case"it":S=1;break;case"itt":S=2;break;case"ittt":S=3;break;case"itttt":S=4;break;default:S>0&&S--;break}F!==null&&(a.add(F.toString()),d.push(F.or(x)),d.sort((V,ee)=>V.compare(ee))),g=T.next}while(!M);P!==null&&(P.end=k.address.add(k.size),c[C]=P)}let f=Object.keys(c).map(g=>c[g]);f.sort((g,v)=>g.begin.compare(v.begin));let p=c[n.and(l).toString()];f.splice(f.indexOf(p),1),f.unshift(p);let u=new ThumbWriter(t,{pc:e}),m=!1,h=null,_=null;return f.forEach(g=>{let v=new ThumbRelocator(g.begin,u),A=g.begin,C=g.end,x=0;do{if(v.readOne()===0)throw new Error("Unexpected end of block");let k=v.input;A=k.address,x=k.size;let{mnemonic:M}=k,S=A.toString();a.has(S)&&u.putLabel(S);let T=!0;switch(M){case"b":u.putBLabel(pe(k.operands[0])),T=!1;break;case"beq.w":u.putBCondLabelWide("eq",pe(k.operands[0])),T=!1;break;case"bne.w":u.putBCondLabelWide("ne",pe(k.operands[0])),T=!1;break;case"beq":case"bne":case"bgt":u.putBCondLabelWide(M.substr(1),pe(k.operands[0])),T=!1;break;case"cbz":{let O=k.operands;u.putCbzRegLabel(O[0].value,pe(O[1])),T=!1;break}case"cbnz":{let O=k.operands;u.putCbnzRegLabel(O[0].value,pe(O[1])),T=!1;break}case"str":case"str.w":{let O=k.operands[1].value,w=O.disp;if(w===o){h=O.base;let j=h!=="r4"?"r4":"r5",D=["r0","r1","r2","r3",j,"r9","r12","lr"];u.putPushRegs(D),u.putMrsRegReg(j,"apsr-nzcvq"),u.putCallAddressWithArguments(i,[h]),u.putMsrRegReg("apsr-nzcvq",j),u.putPopRegs(D),m=!0,T=!1}else s.has(w)&&O.base===h&&(T=!1);break}case"ldr":{let[O,w]=k.operands;if(w.type==="mem"){let j=w.value;j.base[0]==="r"&&j.disp===Wt&&(_=O.value)}break}case"blx":k.operands[0].value===_&&(u.putLdrRegRegOffset("r0","r0",4),u.putCallAddressWithArguments(i,["r0"]),m=!0,_=null,T=!1);break}T?v.writeAll():v.skipOne()}while(!A.add(x).equals(C));v.dispose()}),u.dispose(),m||dr(),new NativeFunction(e.or(1),"void",["pointer"],K)}function $l(t,e,n,r,o,s,i){let c={},a=new Set,l=[n];for(;l.length>0;){let g=l.shift();if(Object.values(c).some(({begin:k,end:M})=>g.compare(k)>=0&&g.compare(M)<0))continue;let A=g.toString(),C={begin:g},x=null,P=!1;do{if(g.equals(r)){P=!0;break}let k;try{k=Instruction.parse(g)}catch(T){if(g.readU32()===0){P=!0;break}else throw T}x=k;let M=c[k.address.toString()];if(M!==void 0){delete c[M.begin.toString()],c[A]=M,M.begin=C.begin,C=null;break}let S=null;switch(k.mnemonic){case"b":S=ptr(k.operands[0].value),P=!0;break;case"b.eq":case"b.ne":case"b.le":case"b.gt":S=ptr(k.operands[0].value);break;case"cbz":case"cbnz":S=ptr(k.operands[1].value);break;case"tbz":case"tbnz":S=ptr(k.operands[2].value);break;case"ret":P=!0;break}S!==null&&(a.add(S.toString()),l.push(S),l.sort((T,O)=>T.compare(O))),g=k.next}while(!P);C!==null&&(C.end=x.address.add(x.size),c[A]=C)}let d=Object.keys(c).map(g=>c[g]);d.sort((g,v)=>g.begin.compare(v.begin));let f=c[n.toString()];d.splice(d.indexOf(f),1),d.unshift(f);let p=new Arm64Writer(t,{pc:e});p.putBLabel("performTransition");let u=e.add(p.offset);p.putPushAllXRegisters(),p.putCallAddressWithArguments(i,["x0"]),p.putPopAllXRegisters(),p.putRet(),p.putLabel("performTransition");let m=!1,h=null,_=null;return d.forEach(g=>{let v=g.end.sub(g.begin).toInt32(),A=new Arm64Relocator(g.begin,p),C;for(;(C=A.readOne())!==0;){let x=A.input,{mnemonic:P}=x,k=x.address.toString();a.has(k)&&p.putLabel(k);let M=!0;switch(P){case"b":p.putBLabel(pe(x.operands[0])),M=!1;break;case"b.eq":case"b.ne":case"b.le":case"b.gt":p.putBCondLabel(P.substr(2),pe(x.operands[0])),M=!1;break;case"cbz":{let S=x.operands;p.putCbzRegLabel(S[0].value,pe(S[1])),M=!1;break}case"cbnz":{let S=x.operands;p.putCbnzRegLabel(S[0].value,pe(S[1])),M=!1;break}case"tbz":{let S=x.operands;p.putTbzRegImmLabel(S[0].value,S[1].value.valueOf(),pe(S[2])),M=!1;break}case"tbnz":{let S=x.operands;p.putTbnzRegImmLabel(S[0].value,S[1].value.valueOf(),pe(S[2])),M=!1;break}case"str":{let S=x.operands,T=S[0].value,O=S[1].value,w=O.disp;T==="xzr"&&w===o?(h=O.base,p.putPushRegReg("x0","lr"),p.putMovRegReg("x0",h),p.putBlImm(u),p.putPopRegReg("x0","lr"),m=!0,M=!1):s.has(w)&&O.base===h&&(M=!1);break}case"ldr":{let S=x.operands,T=S[1].value;T.base[0]==="x"&&T.disp===Wt&&(_=S[0].value);break}case"blr":x.operands[0].value===_&&(p.putLdrRegRegOffset("x0","x0",8),p.putCallAddressWithArguments(i,["x0"]),m=!0,_=null,M=!1);break}if(M?A.writeAll():A.skipOne(),C===v)break}A.dispose()}),p.dispose(),m||dr(),new NativeFunction(e,"void",["pointer"],K)}function dr(){throw new Error("Unable to parse ART internals; please file a bug")}function Hl(t){let e=t["art::ArtMethod::PrettyMethod"];e!==void 0&&(Interceptor.attach(e.impl,oe.hooks.ArtMethod.prettyMethod),Interceptor.flush())}function pe(t){return ptr(t.value).toString()}function Zl(t,e){return new NativeFunction(t,"pointer",e,K)}function ql(t,e){let n=new NativeFunction(t,"void",["pointer"].concat(e),K);return function(){let r=Memory.alloc(E);return n(r,...arguments),r.readPointer()}}function zt(t,e){let{arch:n}=Process;switch(n){case"ia32":case"arm64":{let r;n==="ia32"?r=et(64,i=>{let c=1+e.length,a=c*4;i.putSubRegImm("esp",a);for(let l=0;l!==c;l++){let d=l*4;i.putMovRegRegOffsetPtr("eax","esp",a+4+d),i.putMovRegOffsetPtrReg("esp",d,"eax")}i.putCallAddress(t),i.putAddRegImm("esp",a-4),i.putRet()}):r=et(32,i=>{i.putMovRegReg("x8","x0"),e.forEach((c,a)=>{i.putMovRegReg("x"+a,"x"+(a+1))}),i.putLdrRegAddress("x7",t),i.putBrReg("x7")});let o=new NativeFunction(r,"void",["pointer"].concat(e),K),s=function(...i){o(...i)};return s.handle=r,s.impl=t,s}default:{let r=new NativeFunction(t,"void",["pointer"].concat(e),K);return r.impl=t,r}}}var Zt=class{constructor(){this.handle=Memory.alloc(gt)}dispose(){let[e,n]=this._getData();n||G().$delete(e)}disposeToString(){let e=this.toString();return this.dispose(),e}toString(){let[e]=this._getData();return e.readUtf8String()}_getData(){let e=this.handle,n=(e.readU8()&1)===0;return[n?e.add(1):e.add(2*E).readPointer(),n]}},Wn=class{$delete(){this.dispose(),G().$delete(this)}constructor(e,n){this.handle=e,this._begin=e,this._end=e.add(E),this._storage=e.add(2*E),this._elementSize=n}init(){this.begin=NULL,this.end=NULL,this.storage=NULL}dispose(){G().$delete(this.begin)}get begin(){return this._begin.readPointer()}set begin(e){this._begin.writePointer(e)}get end(){return this._end.readPointer()}set end(e){this._end.writePointer(e)}get storage(){return this._storage.readPointer()}set storage(e){this._storage.writePointer(e)}get size(){return this.end.sub(this.begin).toInt32()/this._elementSize}},yt=class t extends Wn{static $new(){let e=new t(G().$new(bc));return e.init(),e}constructor(e){super(e,E)}get handles(){let e=[],n=this.begin,r=this.end;for(;!n.equals(r);)e.push(n.readPointer()),n=n.add(E);return e}},Wl=0,Ao=E,No=Ao+4,Kl=-1,qt=class t{$delete(){this.dispose(),G().$delete(this)}constructor(e){this.handle=e,this._link=e.add(Wl),this._numberOfReferences=e.add(Ao)}init(e,n){this.link=e,this.numberOfReferences=n}dispose(){}get link(){return new t(this._link.readPointer())}set link(e){this._link.writePointer(e)}get numberOfReferences(){return this._numberOfReferences.readS32()}set numberOfReferences(e){this._numberOfReferences.writeS32(e)}},Co=ed(No),To=Co+E,Ql=To+E,bt=class t extends qt{static $new(e,n){let r=new t(G().$new(Ql));return r.init(e,n),r}constructor(e){super(e),this._self=e.add(Co),this._currentScope=e.add(To);let o=(64-E-4-4)/4;this._scopeLayout=_t.layoutForCapacity(o),this._topHandleScopePtr=null}init(e,n){let r=e.add(tt(n).offset.topHandleScope);this._topHandleScopePtr=r,super.init(r.readPointer(),Kl),this.self=e,this.currentScope=_t.$new(this._scopeLayout),r.writePointer(this)}dispose(){this._topHandleScopePtr.writePointer(this.link);let e;for(;(e=this.currentScope)!==null;){let n=e.link;e.$delete(),this.currentScope=n}}get self(){return this._self.readPointer()}set self(e){this._self.writePointer(e)}get currentScope(){let e=this._currentScope.readPointer();return e.isNull()?null:new _t(e,this._scopeLayout)}set currentScope(e){this._currentScope.writePointer(e)}newHandle(e){return this.currentScope.newHandle(e)}},_t=class t extends qt{static $new(e){let n=new t(G().$new(e.size),e);return n.init(),n}constructor(e,n){super(e);let{offset:r}=n;this._refsStorage=e.add(r.refsStorage),this._pos=e.add(r.pos),this._layout=n}init(){super.init(NULL,this._layout.numberOfReferences),this.pos=0}get pos(){return this._pos.readU32()}set pos(e){this._pos.writeU32(e)}newHandle(e){let n=this.pos,r=this._refsStorage.add(n*4);return r.writeS32(e.toInt32()),this.pos=n+1,r}static layoutForCapacity(e){let n=No,r=n+e*4;return{size:r+4,numberOfReferences:e,offset:{refsStorage:n,pos:r}}}},Yl={arm:function(t,e){let n=Process.pageSize,r=Memory.alloc(n);Memory.protect(r,n,"rwx");let o=new NativeCallback(e,"void",["pointer"]);r._onMatchCallback=o;let s=[26625,18947,17041,53505,19202,18200,18288,48896],i=s.length*2,c=i+4,a=c+4;return Memory.patchCode(r,a,function(l){s.forEach((d,f)=>{l.add(f*2).writeU16(d)}),l.add(i).writeS32(t),l.add(c).writePointer(o)}),r.or(1)},arm64:function(t,e){let n=Process.pageSize,r=Memory.alloc(n);Memory.protect(r,n,"rwx");let o=new NativeCallback(e,"void",["pointer"]);r._onMatchCallback=o;let s=[3107979265,402653378,1795293247,1409286241,1476395139,3592355936,3596551104],i=s.length*4,c=i+4,a=c+8;return Memory.patchCode(r,a,function(l){s.forEach((d,f)=>{l.add(f*4).writeU32(d)}),l.add(i).writeS32(t),l.add(c).writePointer(o)}),r}};function ur(t,e){return(Yl[Process.arch]||Xl)(t,e)}function Xl(t,e){return new NativeCallback(n=>{n.readS32()===t&&e(n)},"void",["pointer","pointer"])}function ed(t){let e=t%E;return e!==0?t+E-e:t}var td=4,{pointerSize:J}=Process,nd=256,rd=65536,od=131072,sd=33554432,id=67108864,ad=134217728,$e={exceptions:"propagate"},xo=le(vd),cd=le(Sd),ld=le(gd),fr=null,pr=!1,Xt=new Map,Et=new Map;function Ne(){return fr===null&&(fr=dd()),fr}function dd(){let t=Process.enumerateModules().filter(a=>/jvm.(dll|dylib|so)$/.test(a.name));if(t.length===0)return null;let e=t[0],n={flavor:"jvm"},r=Process.platform==="windows"?[{module:e,functions:{JNI_GetCreatedJavaVMs:["JNI_GetCreatedJavaVMs","int",["pointer","int","pointer"]],JVM_Sleep:["JVM_Sleep","void",["pointer","pointer","long"]],"VMThread::execute":["VMThread::execute","void",["pointer"]],"Method::size":["Method::size","int",["int"]],"Method::set_native_function":["Method::set_native_function","void",["pointer","pointer","int"]],"Method::clear_native_function":["Method::clear_native_function","void",["pointer"]],"Method::jmethod_id":["Method::jmethod_id","pointer",["pointer"]],"ClassLoaderDataGraph::classes_do":["ClassLoaderDataGraph::classes_do","void",["pointer"]],"NMethodSweeper::sweep_code_cache":["NMethodSweeper::sweep_code_cache","void",[]],"OopMapCache::flush_obsolete_entries":["OopMapCache::flush_obsolete_entries","void",["pointer"]]},variables:{"VM_RedefineClasses::`vftable'":function(a){this.vtableRedefineClasses=a},"VM_RedefineClasses::doit":function(a){this.redefineClassesDoIt=a},"VM_RedefineClasses::doit_prologue":function(a){this.redefineClassesDoItPrologue=a},"VM_RedefineClasses::doit_epilogue":function(a){this.redefineClassesDoItEpilogue=a},"VM_RedefineClasses::allow_nested_vm_operations":function(a){this.redefineClassesAllow=a},"NMethodSweeper::_traversals":function(a){this.traversals=a},"NMethodSweeper::_should_sweep":function(a){this.shouldSweep=a}},optionals:[]}]:[{module:e,functions:{JNI_GetCreatedJavaVMs:["JNI_GetCreatedJavaVMs","int",["pointer","int","pointer"]],_ZN6Method4sizeEb:["Method::size","int",["int"]],_ZN6Method19set_native_functionEPhb:["Method::set_native_function","void",["pointer","pointer","int"]],_ZN6Method21clear_native_functionEv:["Method::clear_native_function","void",["pointer"]],_ZN6Method24restore_unshareable_infoEP10JavaThread:["Method::restore_unshareable_info","void",["pointer","pointer"]],_ZN6Method24restore_unshareable_infoEP6Thread:["Method::restore_unshareable_info","void",["pointer","pointer"]],_ZN6Method11link_methodERK12methodHandleP10JavaThread:["Method::link_method","void",["pointer","pointer","pointer"]],_ZN6Method10jmethod_idEv:["Method::jmethod_id","pointer",["pointer"]],_ZN6Method10clear_codeEv:function(a){let l=new NativeFunction(a,"void",["pointer"],$e);this["Method::clear_code"]=function(d){l(d)}},_ZN6Method10clear_codeEb:function(a){let l=new NativeFunction(a,"void",["pointer","int"],$e),d=0;this["Method::clear_code"]=function(f){l(f,d)}},_ZN18VM_RedefineClasses19mark_dependent_codeEP13InstanceKlass:["VM_RedefineClasses::mark_dependent_code","void",["pointer","pointer"]],_ZN18VM_RedefineClasses20flush_dependent_codeEv:["VM_RedefineClasses::flush_dependent_code","void",[]],_ZN18VM_RedefineClasses20flush_dependent_codeEP13InstanceKlassP6Thread:["VM_RedefineClasses::flush_dependent_code","void",["pointer","pointer","pointer"]],_ZN18VM_RedefineClasses20flush_dependent_codeE19instanceKlassHandleP6Thread:["VM_RedefineClasses::flush_dependent_code","void",["pointer","pointer","pointer"]],_ZN19ResolvedMethodTable21adjust_method_entriesEPb:["ResolvedMethodTable::adjust_method_entries","void",["pointer"]],_ZN15MemberNameTable21adjust_method_entriesEP13InstanceKlassPb:["MemberNameTable::adjust_method_entries","void",["pointer","pointer","pointer"]],_ZN17ConstantPoolCache21adjust_method_entriesEPb:function(a){let l=new NativeFunction(a,"void",["pointer","pointer"],$e);this["ConstantPoolCache::adjust_method_entries"]=function(d,f,p){l(d,p)}},_ZN17ConstantPoolCache21adjust_method_entriesEP13InstanceKlassPb:function(a){let l=new NativeFunction(a,"void",["pointer","pointer","pointer"],$e);this["ConstantPoolCache::adjust_method_entries"]=function(d,f,p){l(d,f,p)}},_ZN20ClassLoaderDataGraph10classes_doEP12KlassClosure:["ClassLoaderDataGraph::classes_do","void",["pointer"]],_ZN20ClassLoaderDataGraph22clean_deallocate_listsEb:["ClassLoaderDataGraph::clean_deallocate_lists","void",["int"]],_ZN10JavaThread27thread_from_jni_environmentEP7JNIEnv_:["JavaThread::thread_from_jni_environment","pointer",["pointer"]],_ZN8VMThread7executeEP12VM_Operation:["VMThread::execute","void",["pointer"]],_ZN11OopMapCache22flush_obsolete_entriesEv:["OopMapCache::flush_obsolete_entries","void",["pointer"]],_ZN14NMethodSweeper11force_sweepEv:["NMethodSweeper::force_sweep","void",[]],_ZN14NMethodSweeper16sweep_code_cacheEv:["NMethodSweeper::sweep_code_cache","void",[]],_ZN14NMethodSweeper17sweep_in_progressEv:["NMethodSweeper::sweep_in_progress","bool",[]],JVM_Sleep:["JVM_Sleep","void",["pointer","pointer","long"]]},variables:{_ZN18VM_RedefineClasses14_the_class_oopE:function(a){this.redefineClass=a},_ZN18VM_RedefineClasses10_the_classE:function(a){this.redefineClass=a},_ZN18VM_RedefineClasses25AdjustCpoolCacheAndVtable8do_klassEP5Klass:function(a){this.doKlass=a},_ZN18VM_RedefineClasses22AdjustAndCleanMetadata8do_klassEP5Klass:function(a){this.doKlass=a},_ZTV18VM_RedefineClasses:function(a){this.vtableRedefineClasses=a},_ZN18VM_RedefineClasses4doitEv:function(a){this.redefineClassesDoIt=a},_ZN18VM_RedefineClasses13doit_prologueEv:function(a){this.redefineClassesDoItPrologue=a},_ZN18VM_RedefineClasses13doit_epilogueEv:function(a){this.redefineClassesDoItEpilogue=a},_ZN18VM_RedefineClassesD0Ev:function(a){this.redefineClassesDispose0=a},_ZN18VM_RedefineClassesD1Ev:function(a){this.redefineClassesDispose1=a},_ZNK18VM_RedefineClasses26allow_nested_vm_operationsEv:function(a){this.redefineClassesAllow=a},_ZNK18VM_RedefineClasses14print_on_errorEP12outputStream:function(a){this.redefineClassesOnError=a},_ZN13InstanceKlass33create_new_default_vtable_indicesEiP10JavaThread:function(a){this.createNewDefaultVtableIndices=a},_ZN13InstanceKlass33create_new_default_vtable_indicesEiP6Thread:function(a){this.createNewDefaultVtableIndices=a},_ZN19Abstract_VM_Version19jre_release_versionEv:function(a){let d=new NativeFunction(a,"pointer",[],$e)().readCString();this.version=d.startsWith("1.8")?8:d.startsWith("9.")?9:parseInt(d.slice(0,2),10),this.versionS=d},_ZN14NMethodSweeper11_traversalsE:function(a){this.traversals=a},_ZN14NMethodSweeper21_sweep_fractions_leftE:function(a){this.fractions=a},_ZN14NMethodSweeper13_should_sweepE:function(a){this.shouldSweep=a}},optionals:["_ZN6Method24restore_unshareable_infoEP10JavaThread","_ZN6Method24restore_unshareable_infoEP6Thread","_ZN6Method11link_methodERK12methodHandleP10JavaThread","_ZN6Method10clear_codeEv","_ZN6Method10clear_codeEb","_ZN18VM_RedefineClasses19mark_dependent_codeEP13InstanceKlass","_ZN18VM_RedefineClasses20flush_dependent_codeEv","_ZN18VM_RedefineClasses20flush_dependent_codeEP13InstanceKlassP6Thread","_ZN18VM_RedefineClasses20flush_dependent_codeE19instanceKlassHandleP6Thread","_ZN19ResolvedMethodTable21adjust_method_entriesEPb","_ZN15MemberNameTable21adjust_method_entriesEP13InstanceKlassPb","_ZN17ConstantPoolCache21adjust_method_entriesEPb","_ZN17ConstantPoolCache21adjust_method_entriesEP13InstanceKlassPb","_ZN20ClassLoaderDataGraph22clean_deallocate_listsEb","_ZN10JavaThread27thread_from_jni_environmentEP7JNIEnv_","_ZN14NMethodSweeper11force_sweepEv","_ZN14NMethodSweeper17sweep_in_progressEv","_ZN18VM_RedefineClasses14_the_class_oopE","_ZN18VM_RedefineClasses10_the_classE","_ZN18VM_RedefineClasses25AdjustCpoolCacheAndVtable8do_klassEP5Klass","_ZN18VM_RedefineClasses22AdjustAndCleanMetadata8do_klassEP5Klass","_ZN18VM_RedefineClassesD0Ev","_ZN18VM_RedefineClassesD1Ev","_ZNK18VM_RedefineClasses14print_on_errorEP12outputStream","_ZN13InstanceKlass33create_new_default_vtable_indicesEiP10JavaThread","_ZN13InstanceKlass33create_new_default_vtable_indicesEiP6Thread","_ZN14NMethodSweeper21_sweep_fractions_leftE"]}],o=[];if(r.forEach(function(a){let l=a.module,d=a.functions||{},f=a.variables||{},p=new Set(a.optionals||[]),u=l.enumerateExports().reduce(function(h,_){return h[_.name]=_,h},{}),m=l.enumerateSymbols().reduce(function(h,_){return h[_.name]=_,h},u);Object.keys(d).forEach(function(h){let _=m[h];if(_!==void 0){let g=d[h];typeof g=="function"?g.call(n,_.address):n[g[0]]=new NativeFunction(_.address,g[1],g[2],$e)}else p.has(h)||o.push(h)}),Object.keys(f).forEach(function(h){let _=m[h];_!==void 0?f[h].call(n,_.address):p.has(h)||o.push(h)})}),o.length>0)throw new Error("Java API only partially available; please file a bug. Missing: "+o.join(", "));let s=Memory.alloc(J),i=Memory.alloc(td);if(de("JNI_GetCreatedJavaVMs",n.JNI_GetCreatedJavaVMs(s,1,i)),i.readInt()===0)return null;n.vm=s.readPointer();let c=Process.platform==="windows"?{$new:["??2@YAPEAX_K@Z","pointer",["ulong"]],$delete:["??3@YAXPEAX@Z","void",["pointer"]]}:{$new:["_Znwm","pointer",["ulong"]],$delete:["_ZdlPv","void",["pointer"]]};for(let[a,[l,d,f]]of Object.entries(c)){let p=Module.findGlobalExportByName(l);if(p===null&&(p=DebugSymbol.fromName(l).address,p.isNull()))throw new Error(`unable to find C++ allocator API, missing: '${l}'`);n[a]=new NativeFunction(p,d,f,$e)}return n.jvmti=ud(n),n["JavaThread::thread_from_jni_environment"]===void 0&&(n["JavaThread::thread_from_jni_environment"]=pd(n)),n}function ud(t){let e=new Ae(t),n;return e.perform(()=>{let r=e.tryGetEnvHandle(Pt.v1_0);if(r===null)throw new Error("JVMTI not available");n=new ke(r,e);let o=Memory.alloc(8);o.writeU64(jt.canTagObjects);let s=n.addCapabilities(o);de("getEnvJvmti::AddCapabilities",s)}),n}var fd={x64:hd};function pd(t){let e=null,n=fd[Process.arch];if(n!==void 0){let o=new Ae(t).perform(s=>s.handle.readPointer().add(6*J).readPointer());e=xe(o,n,{limit:11})}return e===null?()=>{throw new Error("Unable to make thread_from_jni_environment() helper for the current architecture")}:r=>r.add(e)}function hd(t){if(t.mnemonic!=="lea")return null;let{base:e,disp:n}=t.operands[1].value;return e==="rdi"&&n<0?n:null}function Oo(t,e){}var hr=class{constructor(e){this.methodId=e,this.method=e.readPointer(),this.originalMethod=null,this.newMethod=null,this.resolved=null,this.impl=null,this.key=e.toString(16)}replace(e,n,r,o,s){let{key:i}=this,c=Et.get(i);c!==void 0&&(Et.delete(i),this.method=c.method,this.originalMethod=c.originalMethod,this.newMethod=c.newMethod,this.resolved=c.resolved),this.impl=e,Xt.set(i,this),Lo(o)}revert(e){let{key:n}=this;Xt.delete(n),Et.set(n,this),Lo(e)}resolveTarget(e,n,r,o){let{resolved:s,originalMethod:i,methodId:c}=this;if(s!==null)return s;if(i===null)return c;i.oldMethod.vtableIndexPtr.writeS32(-2);let l=Memory.alloc(J);return l.writePointer(this.method),this.resolved=l,l}};function Lo(t){pr||(pr=!0,Script.nextTick(md,t))}function md(t){let e=new Map(Xt),n=new Map(Et);Xt.clear(),Et.clear(),pr=!1,t.perform(r=>{let o=Ne(),s=o["JavaThread::thread_from_jni_environment"](r.handle),i=!1;Po(()=>{e.forEach(c=>{let{method:a,originalMethod:l,impl:d,methodId:f,newMethod:p}=c;l===null?(c.originalMethod=Ro(a),c.newMethod=yd(a,d,s),Mo(c.newMethod,f,s)):o["Method::set_native_function"](p.method,d,0)}),n.forEach(c=>{let{originalMethod:a,methodId:l,newMethod:d}=c;if(a!==null){bd(a);let f=a.oldMethod;f.oldMethod=d,Mo(f,l,s),i=!0}})}),i&&_d(r.handle)})}function _d(t){let{fractions:e,shouldSweep:n,traversals:r,"NMethodSweeper::sweep_code_cache":o,"NMethodSweeper::sweep_in_progress":s,"NMethodSweeper::force_sweep":i,JVM_Sleep:c}=Ne();if(i!==void 0)Thread.sleep(.05),i(),Thread.sleep(.05),i();else{let a=r.readS64(),l=a+2;for(;l>a;)e.writeS32(1),c(t,NULL,50),s()||Po(()=>{Thread.sleep(.05)}),n.readU8()===0&&(e.writeS32(1),o()),a=r.readS64()}}function Po(t,e,n){let{execute:r,vtable:o,vtableSize:s,doItOffset:i,prologueOffset:c,epilogueOffset:a}=ld(),l=Memory.dup(o,s),d=Memory.alloc(J*25);d.writePointer(l);let f=new NativeCallback(t,"void",["pointer"]);l.add(i).writePointer(f);let p=null;e!==void 0&&(p=new NativeCallback(e,"int",["pointer"]),l.add(c).writePointer(p));let u=null;n!==void 0&&(u=new NativeCallback(n,"void",["pointer"]),l.add(a).writePointer(u)),r(d)}function gd(){let{vtableRedefineClasses:t,redefineClassesDoIt:e,redefineClassesDoItPrologue:n,redefineClassesDoItEpilogue:r,redefineClassesOnError:o,redefineClassesAllow:s,redefineClassesDispose0:i,redefineClassesDispose1:c,"VMThread::execute":a}=Ne(),l=t.add(2*J),d=15*J,f=Memory.dup(l,d),p=new NativeCallback(()=>{},"void",["pointer"]),u,m,h;for(let _=0;_!==d;_+=J){let g=f.add(_),v=g.readPointer();o!==void 0&&v.equals(o)||i!==void 0&&v.equals(i)||c!==void 0&&v.equals(c)?g.writePointer(p):v.equals(e)?u=_:v.equals(n)?(m=_,g.writePointer(s)):v.equals(r)&&(h=_,g.writePointer(p))}return{execute:a,emptyCallback:p,vtable:f,vtableSize:d,doItOffset:u,prologueOffset:m,epilogueOffset:h}}function jo(t){return new hr(t)}function Mo(t,e,n){let{method:r,oldMethod:o}=t,s=Ne();t.methodsArray.add(t.methodIndex*J).writePointer(r),t.vtableIndex>=0&&t.vtable.add(t.vtableIndex*J).writePointer(r),e.writePointer(r),o.accessFlagsPtr.writeU32((o.accessFlags|rd|od)>>>0);let i=s["OopMapCache::flush_obsolete_entries"];if(i!==void 0){let{oopMapCache:m}=t;m.isNull()||i(m)}let c=s["VM_RedefineClasses::mark_dependent_code"],a=s["VM_RedefineClasses::flush_dependent_code"];c!==void 0?(c(NULL,t.instanceKlass),a()):a(NULL,t.instanceKlass,n);let l=Memory.alloc(1);l.writeU8(1),s["ConstantPoolCache::adjust_method_entries"](t.cache,t.instanceKlass,l);let d=Memory.alloc(3*J),f=Memory.alloc(J);f.writePointer(s.doKlass),d.writePointer(f),d.add(J).writePointer(n),d.add(2*J).writePointer(n),s.redefineClass!==void 0&&s.redefineClass.writePointer(t.instanceKlass),s["ClassLoaderDataGraph::classes_do"](d);let p=s["ResolvedMethodTable::adjust_method_entries"];if(p!==void 0)p(l);else{let{memberNames:m}=t;if(!m.isNull()){let h=s["MemberNameTable::adjust_method_entries"];h!==void 0&&h(m,t.instanceKlass,l)}}let u=s["ClassLoaderDataGraph::clean_deallocate_lists"];u!==void 0&&u(0)}function yd(t,e,n){let r=Ne(),o=Ro(t);o.constPtr.writePointer(o.const);let s=(o.accessFlags|nd|sd|id|ad)>>>0;if(o.accessFlagsPtr.writeU32(s),o.signatureHandler.writePointer(NULL),o.adapter.writePointer(NULL),o.i2iEntry.writePointer(NULL),r["Method::clear_code"](o.method),o.dataPtr.writePointer(NULL),o.countersPtr.writePointer(NULL),o.stackmapPtr.writePointer(NULL),r["Method::clear_native_function"](o.method),r["Method::set_native_function"](o.method,e,0),r["Method::restore_unshareable_info"](o.method,n),r.version>=17){let i=Memory.alloc(2*J);i.writePointer(o.method),i.add(J).writePointer(n),r["Method::link_method"](o.method,i,n)}return o}function Ro(t){let e=xo(),n=t.add(e.method.constMethodOffset).readPointer(),r=n.add(e.constMethod.sizeOffset).readS32()*J,o=Memory.alloc(r+e.method.size);Memory.copy(o,n,r);let s=o.add(r);Memory.copy(s,t,e.method.size);let i=ko(s,o,r),c=ko(t,n,r);return i.oldMethod=c,i}function ko(t,e,n){let r=Ne(),o=xo(),s=t.add(o.method.constMethodOffset),i=t.add(o.method.methodDataOffset),c=t.add(o.method.methodCountersOffset),a=t.add(o.method.accessFlagsOffset),l=a.readU32(),d=o.getAdapterPointer(t,e),f=t.add(o.method.i2iEntryOffset),p=t.add(o.method.signatureHandlerOffset),u=e.add(o.constMethod.constantPoolOffset).readPointer(),m=e.add(o.constMethod.stackmapDataOffset),h=u.add(o.constantPool.instanceKlassOffset).readPointer(),_=u.add(o.constantPool.cacheOffset).readPointer(),g=cd(),v=h.add(g.methodsOffset).readPointer(),A=v.readS32(),C=v.add(J),x=e.add(o.constMethod.methodIdnumOffset).readU16(),P=t.add(o.method.vtableIndexOffset),k=P.readS32(),M=h.add(g.vtableOffset),S=h.add(g.oopMapCacheOffset).readPointer(),T=r.version>=10?h.add(g.memberNamesOffset).readPointer():NULL;return{method:t,methodSize:o.method.size,const:e,constSize:n,constPtr:s,dataPtr:i,countersPtr:c,stackmapPtr:m,instanceKlass:h,methodsArray:C,methodsCount:A,methodIndex:x,vtableIndex:k,vtableIndexPtr:P,vtable:M,accessFlags:l,accessFlagsPtr:a,adapter:d,i2iEntry:f,signatureHandler:p,memberNames:T,cache:_,oopMapCache:S}}function bd(t){let{oldMethod:e}=t;e.accessFlagsPtr.writeU32(e.accessFlags),e.vtableIndexPtr.writeS32(e.vtableIndex)}function vd(){let t=Ne(),{version:e}=t,n;e>=17?n="method:early":e>=9&&e<=16?n="const-method":n="method:late";let o=t["Method::size"](1)*J,s=J,i=2*J,c=3*J,a=4*J,l=n==="method:early"?J:0,d=a+l,f=d+4,p=f+4+8,u=p+J,m=l!==0?a:u,h=o-2*J,_=o-J,g=8,v=g+J,A=v+J,C=n==="const-method"?J:0,x=A+C,P=x+14,k=2*J,M=3*J;return{getAdapterPointer:C!==0?function(T,O){return O.add(A)}:function(T,O){return T.add(m)},method:{size:o,constMethodOffset:s,methodDataOffset:i,methodCountersOffset:c,accessFlagsOffset:d,vtableIndexOffset:f,i2iEntryOffset:p,nativeFunctionOffset:h,signatureHandlerOffset:_},constMethod:{constantPoolOffset:g,stackmapDataOffset:v,sizeOffset:x,methodIdnumOffset:P},constantPool:{cacheOffset:k,instanceKlassOffset:M}}}var Ed={x64:wd};function Sd(){let{version:t,createNewDefaultVtableIndices:e}=Ne(),n=Ed[Process.arch];if(n===void 0)throw new Error(`Missing vtable offset parser for ${Process.arch}`);let r=xe(e,n,{limit:32});if(r===null)throw new Error("Unable to deduce vtable offset");let o=t>=10&&t<=11||t>=15?17:18,s=r-7*J,i=r-17*J,c=r-o*J;return{vtableOffset:r,methodsOffset:s,memberNamesOffset:i,oopMapCacheOffset:c}}function wd(t){if(t.mnemonic!=="mov")return null;let e=t.operands[0];if(e.type!=="mem")return null;let{value:n}=e;if(n.scale!==1)return null;let{disp:r}=n;return r<256?null:r+16}var Fo=G;try{vt()}catch{Fo=Ne}var St=Fo;var Id=`#include <json-glib/json-glib.h>
#include <string.h>

#define kAccStatic 0x0008
#define kAccConstructor 0x00010000

typedef struct _Model Model;
typedef struct _EnumerateMethodsContext EnumerateMethodsContext;

typedef struct _JavaApi JavaApi;
typedef struct _JavaClassApi JavaClassApi;
typedef struct _JavaMethodApi JavaMethodApi;
typedef struct _JavaFieldApi JavaFieldApi;

typedef struct _JNIEnv JNIEnv;
typedef guint8 jboolean;
typedef gint32 jint;
typedef jint jsize;
typedef gpointer jobject;
typedef jobject jclass;
typedef jobject jstring;
typedef jobject jarray;
typedef jarray jobjectArray;
typedef gpointer jfieldID;
typedef gpointer jmethodID;

typedef struct _jvmtiEnv jvmtiEnv;
typedef enum
{
  JVMTI_ERROR_NONE = 0
} jvmtiError;

typedef struct _ArtApi ArtApi;
typedef guint32 ArtHeapReference;
typedef struct _ArtObject ArtObject;
typedef struct _ArtClass ArtClass;
typedef struct _ArtClassLinker ArtClassLinker;
typedef struct _ArtClassVisitor ArtClassVisitor;
typedef struct _ArtClassVisitorVTable ArtClassVisitorVTable;
typedef struct _ArtMethod ArtMethod;
typedef struct _ArtString ArtString;

typedef union _StdString StdString;
typedef struct _StdStringShort StdStringShort;
typedef struct _StdStringLong StdStringLong;

typedef void (* ArtVisitClassesFunc) (ArtClassLinker * linker, ArtClassVisitor * visitor);
typedef const char * (* ArtGetClassDescriptorFunc) (ArtClass * klass, StdString * storage);
typedef void (* ArtPrettyMethodFunc) (StdString * result, ArtMethod * method, jboolean with_signature);

struct _Model
{
  GHashTable * members;
};

struct _EnumerateMethodsContext
{
  GPatternSpec * class_query;
  GPatternSpec * method_query;
  jboolean include_signature;
  jboolean ignore_case;
  jboolean skip_system_classes;
  GHashTable * groups;
};

struct _JavaClassApi
{
  jmethodID get_declared_methods;
  jmethodID get_declared_fields;
};

struct _JavaMethodApi
{
  jmethodID get_name;
  jmethodID get_modifiers;
};

struct _JavaFieldApi
{
  jmethodID get_name;
  jmethodID get_modifiers;
};

struct _JavaApi
{
  jvmtiEnv * jvmti;
  JavaClassApi clazz;
  JavaMethodApi method;
  JavaFieldApi field;
};

struct _JNIEnv
{
  gpointer * functions;
};

struct _jvmtiEnv
{
  gpointer * functions;
};

struct _ArtApi
{
  gboolean available;

  guint class_offset_ifields;
  guint class_offset_methods;
  guint class_offset_sfields;
  guint class_offset_copied_methods_offset;

  guint method_size;
  guint method_offset_access_flags;

  guint field_size;
  guint field_offset_access_flags;

  guint alignment_padding;

  ArtClassLinker * linker;
  ArtVisitClassesFunc visit_classes;
  ArtGetClassDescriptorFunc get_class_descriptor;
  ArtPrettyMethodFunc pretty_method;

  void (* free) (gpointer mem);
};

struct _ArtObject
{
  ArtHeapReference klass;
  ArtHeapReference monitor;
};

struct _ArtClass
{
  ArtObject parent;

  ArtHeapReference class_loader;
};

struct _ArtClassVisitor
{
  ArtClassVisitorVTable * vtable;
  gpointer user_data;
};

struct _ArtClassVisitorVTable
{
  void (* reserved1) (ArtClassVisitor * self);
  void (* reserved2) (ArtClassVisitor * self);
  jboolean (* visit) (ArtClassVisitor * self, ArtClass * klass);
};

struct _ArtString
{
  ArtObject parent;

  gint32 count;
  guint32 hash_code;

  union
  {
    guint16 value[0];
    guint8 value_compressed[0];
  };
};

struct _StdStringShort
{
  guint8 size;
  gchar data[(3 * sizeof (gpointer)) - sizeof (guint8)];
};

struct _StdStringLong
{
  gsize capacity;
  gsize size;
  gchar * data;
};

union _StdString
{
  StdStringShort s;
  StdStringLong l;
};

static void model_add_method (Model * self, const gchar * name, jmethodID id, jint modifiers);
static void model_add_field (Model * self, const gchar * name, jfieldID id, jint modifiers);
static void model_free (Model * model);

static jboolean collect_matching_class_methods (ArtClassVisitor * self, ArtClass * klass);
static gchar * finalize_method_groups_to_json (GHashTable * groups);
static GPatternSpec * make_pattern_spec (const gchar * pattern, jboolean ignore_case);
static gchar * class_name_from_signature (const gchar * signature);
static gchar * format_method_signature (const gchar * name, const gchar * signature);
static void append_type (GString * output, const gchar ** type);

static gpointer read_art_array (gpointer object_base, guint field_offset, guint length_size, guint * length);

static void std_string_destroy (StdString * str);
static gchar * std_string_c_str (StdString * self);

extern GMutex lock;
extern GArray * models;
extern JavaApi java_api;
extern ArtApi art_api;

void
init (void)
{
  g_mutex_init (&lock);
  models = g_array_new (FALSE, FALSE, sizeof (Model *));
}

void
finalize (void)
{
  guint n, i;

  n = models->len;
  for (i = 0; i != n; i++)
  {
    Model * model = g_array_index (models, Model *, i);
    model_free (model);
  }

  g_array_unref (models);
  g_mutex_clear (&lock);
}

Model *
model_new (jclass class_handle,
           gpointer class_object,
           JNIEnv * env)
{
  Model * model;
  GHashTable * members;
  jvmtiEnv * jvmti = java_api.jvmti;
  gpointer * funcs = env->functions;
  jmethodID (* from_reflected_method) (JNIEnv *, jobject) = funcs[7];
  jfieldID (* from_reflected_field) (JNIEnv *, jobject) = funcs[8];
  jobject (* to_reflected_method) (JNIEnv *, jclass, jmethodID, jboolean) = funcs[9];
  jobject (* to_reflected_field) (JNIEnv *, jclass, jfieldID, jboolean) = funcs[12];
  void (* delete_local_ref) (JNIEnv *, jobject) = funcs[23];
  jobject (* call_object_method) (JNIEnv *, jobject, jmethodID, ...) = funcs[34];
  jint (* call_int_method) (JNIEnv *, jobject, jmethodID, ...) = funcs[49];
  const char * (* get_string_utf_chars) (JNIEnv *, jstring, jboolean *) = funcs[169];
  void (* release_string_utf_chars) (JNIEnv *, jstring, const char *) = funcs[170];
  jsize (* get_array_length) (JNIEnv *, jarray) = funcs[171];
  jobject (* get_object_array_element) (JNIEnv *, jobjectArray, jsize) = funcs[173];
  jsize n, i;

  model = g_new (Model, 1);

  members = g_hash_table_new_full (g_str_hash, g_str_equal, g_free, g_free);
  model->members = members;

  if (jvmti != NULL)
  {
    gpointer * jf = jvmti->functions - 1;
    jvmtiError (* deallocate) (jvmtiEnv *, void * mem) = jf[47];
    jvmtiError (* get_class_methods) (jvmtiEnv *, jclass, jint *, jmethodID **) = jf[52];
    jvmtiError (* get_class_fields) (jvmtiEnv *, jclass, jint *, jfieldID **) = jf[53];
    jvmtiError (* get_field_name) (jvmtiEnv *, jclass, jfieldID, char **, char **, char **) = jf[60];
    jvmtiError (* get_field_modifiers) (jvmtiEnv *, jclass, jfieldID, jint *) = jf[62];
    jvmtiError (* get_method_name) (jvmtiEnv *, jmethodID, char **, char **, char **) = jf[64];
    jvmtiError (* get_method_modifiers) (jvmtiEnv *, jmethodID, jint *) = jf[66];
    jint method_count;
    jmethodID * methods;
    jint field_count;
    jfieldID * fields;
    char * name;
    jint modifiers;

    get_class_methods (jvmti, class_handle, &method_count, &methods);
    for (i = 0; i != method_count; i++)
    {
      jmethodID method = methods[i];

      get_method_name (jvmti, method, &name, NULL, NULL);
      get_method_modifiers (jvmti, method, &modifiers);

      model_add_method (model, name, method, modifiers);

      deallocate (jvmti, name);
    }
    deallocate (jvmti, methods);

    get_class_fields (jvmti, class_handle, &field_count, &fields);
    for (i = 0; i != field_count; i++)
    {
      jfieldID field = fields[i];

      get_field_name (jvmti, class_handle, field, &name, NULL, NULL);
      get_field_modifiers (jvmti, class_handle, field, &modifiers);

      model_add_field (model, name, field, modifiers);

      deallocate (jvmti, name);
    }
    deallocate (jvmti, fields);
  }
  else if (art_api.available)
  {
    gpointer elements;
    guint n, i;
    const guint field_arrays[] = {
      art_api.class_offset_ifields,
      art_api.class_offset_sfields
    };
    guint field_array_cursor;
    gboolean merged_fields = art_api.class_offset_sfields == 0;

    elements = read_art_array (class_object, art_api.class_offset_methods, sizeof (gsize), NULL);
    n = *(guint16 *) (class_object + art_api.class_offset_copied_methods_offset);
    for (i = 0; i != n; i++)
    {
      jmethodID id;
      guint32 access_flags;
      jboolean is_static;
      jobject method, name;
      const char * name_str;
      jint modifiers;

      id = elements + (i * art_api.method_size);

      access_flags = *(guint32 *) (id + art_api.method_offset_access_flags);
      if ((access_flags & kAccConstructor) != 0)
        continue;
      is_static = (access_flags & kAccStatic) != 0;
      method = to_reflected_method (env, class_handle, id, is_static);
      name = call_object_method (env, method, java_api.method.get_name);
      name_str = get_string_utf_chars (env, name, NULL);
      modifiers = access_flags & 0xffff;

      model_add_method (model, name_str, id, modifiers);

      release_string_utf_chars (env, name, name_str);
      delete_local_ref (env, name);
      delete_local_ref (env, method);
    }

    for (field_array_cursor = 0; field_array_cursor != G_N_ELEMENTS (field_arrays); field_array_cursor++)
    {
      jboolean is_static;

      if (field_arrays[field_array_cursor] == 0)
        continue;

      if (!merged_fields)
        is_static = field_array_cursor == 1;

      elements = read_art_array (class_object, field_arrays[field_array_cursor], sizeof (guint32), &n);
      for (i = 0; i != n; i++)
      {
        jfieldID id;
        guint32 access_flags;
        jobject field, name;
        const char * name_str;
        jint modifiers;

        id = elements + (i * art_api.field_size);

        access_flags = *(guint32 *) (id + art_api.field_offset_access_flags);
        if (merged_fields)
          is_static = (access_flags & kAccStatic) != 0;
        field = to_reflected_field (env, class_handle, id, is_static);
        name = call_object_method (env, field, java_api.field.get_name);
        name_str = get_string_utf_chars (env, name, NULL);
        modifiers = access_flags & 0xffff;

        model_add_field (model, name_str, id, modifiers);

        release_string_utf_chars (env, name, name_str);
        delete_local_ref (env, name);
        delete_local_ref (env, field);
      }
    }
  }
  else
  {
    jobject elements;

    elements = call_object_method (env, class_handle, java_api.clazz.get_declared_methods);
    n = get_array_length (env, elements);
    for (i = 0; i != n; i++)
    {
      jobject method, name;
      const char * name_str;
      jmethodID id;
      jint modifiers;

      method = get_object_array_element (env, elements, i);
      name = call_object_method (env, method, java_api.method.get_name);
      name_str = get_string_utf_chars (env, name, NULL);
      id = from_reflected_method (env, method);
      modifiers = call_int_method (env, method, java_api.method.get_modifiers);

      model_add_method (model, name_str, id, modifiers);

      release_string_utf_chars (env, name, name_str);
      delete_local_ref (env, name);
      delete_local_ref (env, method);
    }
    delete_local_ref (env, elements);

    elements = call_object_method (env, class_handle, java_api.clazz.get_declared_fields);
    n = get_array_length (env, elements);
    for (i = 0; i != n; i++)
    {
      jobject field, name;
      const char * name_str;
      jfieldID id;
      jint modifiers;

      field = get_object_array_element (env, elements, i);
      name = call_object_method (env, field, java_api.field.get_name);
      name_str = get_string_utf_chars (env, name, NULL);
      id = from_reflected_field (env, field);
      modifiers = call_int_method (env, field, java_api.field.get_modifiers);

      model_add_field (model, name_str, id, modifiers);

      release_string_utf_chars (env, name, name_str);
      delete_local_ref (env, name);
      delete_local_ref (env, field);
    }
    delete_local_ref (env, elements);
  }

  g_mutex_lock (&lock);
  g_array_append_val (models, model);
  g_mutex_unlock (&lock);

  return model;
}

static void
model_add_method (Model * self,
                  const gchar * name,
                  jmethodID id,
                  jint modifiers)
{
  GHashTable * members = self->members;
  gchar * key, type;
  const gchar * value;

  if (name[0] == '$')
    key = g_strdup_printf ("_%s", name);
  else
    key = g_strdup (name);

  type = (modifiers & kAccStatic) != 0 ? 's' : 'i';

  value = g_hash_table_lookup (members, key);
  if (value == NULL)
    g_hash_table_insert (members, key, g_strdup_printf ("m:%c0x%zx", type, id));
  else
    g_hash_table_insert (members, key, g_strdup_printf ("%s:%c0x%zx", value, type, id));
}

static void
model_add_field (Model * self,
                 const gchar * name,
                 jfieldID id,
                 jint modifiers)
{
  GHashTable * members = self->members;
  gchar * key, type;

  if (name[0] == '$')
    key = g_strdup_printf ("_%s", name);
  else
    key = g_strdup (name);
  while (g_hash_table_contains (members, key))
  {
    gchar * new_key = g_strdup_printf ("_%s", key);
    g_free (key);
    key = new_key;
  }

  type = (modifiers & kAccStatic) != 0 ? 's' : 'i';

  g_hash_table_insert (members, key, g_strdup_printf ("f:%c0x%zx", type, id));
}

static void
model_free (Model * model)
{
  g_hash_table_unref (model->members);

  g_free (model);
}

gboolean
model_has (Model * self,
           const gchar * member)
{
  return g_hash_table_contains (self->members, member);
}

const gchar *
model_find (Model * self,
            const gchar * member)
{
  return g_hash_table_lookup (self->members, member);
}

gchar *
model_list (Model * self)
{
  GString * result;
  GHashTableIter iter;
  guint i;
  const gchar * name;

  result = g_string_sized_new (128);

  g_string_append_c (result, '[');

  g_hash_table_iter_init (&iter, self->members);
  for (i = 0; g_hash_table_iter_next (&iter, (gpointer *) &name, NULL); i++)
  {
    if (i > 0)
      g_string_append_c (result, ',');

    g_string_append_c (result, '"');
    g_string_append (result, name);
    g_string_append_c (result, '"');
  }

  g_string_append_c (result, ']');

  return g_string_free (result, FALSE);
}

gchar *
enumerate_methods_art (const gchar * class_query,
                       const gchar * method_query,
                       jboolean include_signature,
                       jboolean ignore_case,
                       jboolean skip_system_classes)
{
  gchar * result;
  EnumerateMethodsContext ctx;
  ArtClassVisitor visitor;
  ArtClassVisitorVTable visitor_vtable = { NULL, };

  ctx.class_query = make_pattern_spec (class_query, ignore_case);
  ctx.method_query = make_pattern_spec (method_query, ignore_case);
  ctx.include_signature = include_signature;
  ctx.ignore_case = ignore_case;
  ctx.skip_system_classes = skip_system_classes;
  ctx.groups = g_hash_table_new_full (NULL, NULL, NULL, NULL);

  visitor.vtable = &visitor_vtable;
  visitor.user_data = &ctx;

  visitor_vtable.visit = collect_matching_class_methods;

  art_api.visit_classes (art_api.linker, &visitor);

  result = finalize_method_groups_to_json (ctx.groups);

  g_hash_table_unref (ctx.groups);
  g_pattern_spec_free (ctx.method_query);
  g_pattern_spec_free (ctx.class_query);

  return result;
}

static jboolean
collect_matching_class_methods (ArtClassVisitor * self,
                                ArtClass * klass)
{
  EnumerateMethodsContext * ctx = self->user_data;
  const char * descriptor;
  StdString descriptor_storage = { 0, };
  gchar * class_name = NULL;
  gchar * class_name_copy = NULL;
  const gchar * normalized_class_name;
  JsonBuilder * group;
  size_t class_name_length;
  GHashTable * seen_method_names;
  gpointer elements;
  guint n, i;

  if (ctx->skip_system_classes && klass->class_loader == 0)
    goto skip_class;

  descriptor = art_api.get_class_descriptor (klass, &descriptor_storage);
  if (descriptor[0] != 'L')
    goto skip_class;

  class_name = class_name_from_signature (descriptor);

  if (ctx->ignore_case)
  {
    class_name_copy = g_utf8_strdown (class_name, -1);
    normalized_class_name = class_name_copy;
  }
  else
  {
    normalized_class_name = class_name;
  }

  if (!g_pattern_match_string (ctx->class_query, normalized_class_name))
    goto skip_class;

  group = NULL;
  class_name_length = strlen (class_name);
  seen_method_names = ctx->include_signature ? NULL : g_hash_table_new_full (g_str_hash, g_str_equal, g_free, NULL);

  elements = read_art_array (klass, art_api.class_offset_methods, sizeof (gsize), NULL);
  n = *(guint16 *) ((gpointer) klass + art_api.class_offset_copied_methods_offset);
  for (i = 0; i != n; i++)
  {
    ArtMethod * method;
    guint32 access_flags;
    jboolean is_constructor;
    StdString method_name = { 0, };
    const gchar * bare_method_name;
    gchar * bare_method_name_copy = NULL;
    const gchar * normalized_method_name;
    gchar * normalized_method_name_copy = NULL;

    method = elements + (i * art_api.method_size);

    access_flags = *(guint32 *) ((gpointer) method + art_api.method_offset_access_flags);
    is_constructor = (access_flags & kAccConstructor) != 0;

    art_api.pretty_method (&method_name, method, ctx->include_signature);
    bare_method_name = std_string_c_str (&method_name);
    if (ctx->include_signature)
    {
      const gchar * return_type_end, * name_begin;
      GString * name;

      return_type_end = strchr (bare_method_name, ' ');
      name_begin = return_type_end + 1 + class_name_length + 1;
      if (is_constructor && g_str_has_prefix (name_begin, "<clinit>"))
        goto skip_method;

      name = g_string_sized_new (64);

      if (is_constructor)
      {
        g_string_append (name, "$init");
        g_string_append (name, strchr (name_begin, '>') + 1);
      }
      else
      {
        g_string_append (name, name_begin);
      }
      g_string_append (name, ": ");
      g_string_append_len (name, bare_method_name, return_type_end - bare_method_name);

      bare_method_name_copy = g_string_free (name, FALSE);
      bare_method_name = bare_method_name_copy;
    }
    else
    {
      const gchar * name_begin;

      name_begin = bare_method_name + class_name_length + 1;
      if (is_constructor && strcmp (name_begin, "<clinit>") == 0)
        goto skip_method;

      if (is_constructor)
        bare_method_name = "$init";
      else
        bare_method_name += class_name_length + 1;
    }

    if (seen_method_names != NULL && g_hash_table_contains (seen_method_names, bare_method_name))
      goto skip_method;

    if (ctx->ignore_case)
    {
      normalized_method_name_copy = g_utf8_strdown (bare_method_name, -1);
      normalized_method_name = normalized_method_name_copy;
    }
    else
    {
      normalized_method_name = bare_method_name;
    }

    if (!g_pattern_match_string (ctx->method_query, normalized_method_name))
      goto skip_method;

    if (group == NULL)
    {
      group = g_hash_table_lookup (ctx->groups, GUINT_TO_POINTER (klass->class_loader));
      if (group == NULL)
      {
        group = json_builder_new_immutable ();
        g_hash_table_insert (ctx->groups, GUINT_TO_POINTER (klass->class_loader), group);

        json_builder_begin_object (group);

        json_builder_set_member_name (group, "loader");
        json_builder_add_int_value (group, klass->class_loader);

        json_builder_set_member_name (group, "classes");
        json_builder_begin_array (group);
      }

      json_builder_begin_object (group);

      json_builder_set_member_name (group, "name");
      json_builder_add_string_value (group, class_name);

      json_builder_set_member_name (group, "methods");
      json_builder_begin_array (group);
    }

    json_builder_add_string_value (group, bare_method_name);

    if (seen_method_names != NULL)
      g_hash_table_add (seen_method_names, g_strdup (bare_method_name));

skip_method:
    g_free (normalized_method_name_copy);
    g_free (bare_method_name_copy);
    std_string_destroy (&method_name);
  }

  if (seen_method_names != NULL)
    g_hash_table_unref (seen_method_names);

  if (group == NULL)
    goto skip_class;

  json_builder_end_array (group);
  json_builder_end_object (group);

skip_class:
  g_free (class_name_copy);
  g_free (class_name);
  std_string_destroy (&descriptor_storage);

  return TRUE;
}

gchar *
enumerate_methods_jvm (const gchar * class_query,
                       const gchar * method_query,
                       jboolean include_signature,
                       jboolean ignore_case,
                       jboolean skip_system_classes,
                       JNIEnv * env)
{
  gchar * result;
  GPatternSpec * class_pattern, * method_pattern;
  GHashTable * groups;
  gpointer * ef = env->functions;
  jobject (* new_global_ref) (JNIEnv *, jobject) = ef[21];
  void (* delete_local_ref) (JNIEnv *, jobject) = ef[23];
  jboolean (* is_same_object) (JNIEnv *, jobject, jobject) = ef[24];
  jvmtiEnv * jvmti = java_api.jvmti;
  gpointer * jf = jvmti->functions - 1;
  jvmtiError (* deallocate) (jvmtiEnv *, void * mem) = jf[47];
  jvmtiError (* get_class_signature) (jvmtiEnv *, jclass, char **, char **) = jf[48];
  jvmtiError (* get_class_methods) (jvmtiEnv *, jclass, jint *, jmethodID **) = jf[52];
  jvmtiError (* get_class_loader) (jvmtiEnv *, jclass, jobject *) = jf[57];
  jvmtiError (* get_method_name) (jvmtiEnv *, jmethodID, char **, char **, char **) = jf[64];
  jvmtiError (* get_loaded_classes) (jvmtiEnv *, jint *, jclass **) = jf[78];
  jint class_count, class_index;
  jclass * classes;

  class_pattern = make_pattern_spec (class_query, ignore_case);
  method_pattern = make_pattern_spec (method_query, ignore_case);
  groups = g_hash_table_new_full (NULL, NULL, NULL, NULL);

  if (get_loaded_classes (jvmti, &class_count, &classes) != JVMTI_ERROR_NONE)
    goto emit_results;

  for (class_index = 0; class_index != class_count; class_index++)
  {
    jclass klass = classes[class_index];
    jobject loader = NULL;
    gboolean have_loader = FALSE;
    char * signature = NULL;
    gchar * class_name = NULL;
    gchar * class_name_copy = NULL;
    const gchar * normalized_class_name;
    jint method_count, method_index;
    jmethodID * methods = NULL;
    JsonBuilder * group = NULL;
    GHashTable * seen_method_names = NULL;

    if (skip_system_classes)
    {
      if (get_class_loader (jvmti, klass, &loader) != JVMTI_ERROR_NONE)
        goto skip_class;
      have_loader = TRUE;

      if (loader == NULL)
        goto skip_class;
    }

    if (get_class_signature (jvmti, klass, &signature, NULL) != JVMTI_ERROR_NONE)
      goto skip_class;

    class_name = class_name_from_signature (signature);

    if (ignore_case)
    {
      class_name_copy = g_utf8_strdown (class_name, -1);
      normalized_class_name = class_name_copy;
    }
    else
    {
      normalized_class_name = class_name;
    }

    if (!g_pattern_match_string (class_pattern, normalized_class_name))
      goto skip_class;

    if (get_class_methods (jvmti, klass, &method_count, &methods) != JVMTI_ERROR_NONE)
      goto skip_class;

    if (!include_signature)
      seen_method_names = g_hash_table_new_full (g_str_hash, g_str_equal, g_free, NULL);

    for (method_index = 0; method_index != method_count; method_index++)
    {
      jmethodID method = methods[method_index];
      const gchar * method_name;
      char * method_name_value = NULL;
      char * method_signature_value = NULL;
      gchar * method_name_copy = NULL;
      const gchar * normalized_method_name;
      gchar * normalized_method_name_copy = NULL;

      if (get_method_name (jvmti, method, &method_name_value, include_signature ? &method_signature_value : NULL, NULL) != JVMTI_ERROR_NONE)
        goto skip_method;
      method_name = method_name_value;

      if (method_name[0] == '<')
      {
        if (strcmp (method_name, "<init>") == 0)
          method_name = "$init";
        else if (strcmp (method_name, "<clinit>") == 0)
          goto skip_method;
      }

      if (include_signature)
      {
        method_name_copy = format_method_signature (method_name, method_signature_value);
        method_name = method_name_copy;
      }

      if (seen_method_names != NULL && g_hash_table_contains (seen_method_names, method_name))
        goto skip_method;

      if (ignore_case)
      {
        normalized_method_name_copy = g_utf8_strdown (method_name, -1);
        normalized_method_name = normalized_method_name_copy;
      }
      else
      {
        normalized_method_name = method_name;
      }

      if (!g_pattern_match_string (method_pattern, normalized_method_name))
        goto skip_method;

      if (group == NULL)
      {
        if (!have_loader && get_class_loader (jvmti, klass, &loader) != JVMTI_ERROR_NONE)
          goto skip_method;

        if (loader == NULL)
        {
          group = g_hash_table_lookup (groups, NULL);
        }
        else
        {
          GHashTableIter iter;
          jobject cur_loader;
          JsonBuilder * cur_group;

          g_hash_table_iter_init (&iter, groups);
          while (g_hash_table_iter_next (&iter, (gpointer *) &cur_loader, (gpointer *) &cur_group))
          {
            if (cur_loader != NULL && is_same_object (env, cur_loader, loader))
            {
              group = cur_group;
              break;
            }
          }
        }

        if (group == NULL)
        {
          jobject l;
          gchar * str;

          l = (loader != NULL) ? new_global_ref (env, loader) : NULL;

          group = json_builder_new_immutable ();
          g_hash_table_insert (groups, l, group);

          json_builder_begin_object (group);

          json_builder_set_member_name (group, "loader");
          str = g_strdup_printf ("0x%" G_GSIZE_MODIFIER "x", GPOINTER_TO_SIZE (l));
          json_builder_add_string_value (group, str);
          g_free (str);

          json_builder_set_member_name (group, "classes");
          json_builder_begin_array (group);
        }

        json_builder_begin_object (group);

        json_builder_set_member_name (group, "name");
        json_builder_add_string_value (group, class_name);

        json_builder_set_member_name (group, "methods");
        json_builder_begin_array (group);
      }

      json_builder_add_string_value (group, method_name);

      if (seen_method_names != NULL)
        g_hash_table_add (seen_method_names, g_strdup (method_name));

skip_method:
      g_free (normalized_method_name_copy);
      g_free (method_name_copy);
      deallocate (jvmti, method_signature_value);
      deallocate (jvmti, method_name_value);
    }

skip_class:
    if (group != NULL)
    {
      json_builder_end_array (group);
      json_builder_end_object (group);
    }

    if (seen_method_names != NULL)
      g_hash_table_unref (seen_method_names);

    deallocate (jvmti, methods);

    g_free (class_name_copy);
    g_free (class_name);
    deallocate (jvmti, signature);

    if (loader != NULL)
      delete_local_ref (env, loader);

    delete_local_ref (env, klass);
  }

  deallocate (jvmti, classes);

emit_results:
  result = finalize_method_groups_to_json (groups);

  g_hash_table_unref (groups);
  g_pattern_spec_free (method_pattern);
  g_pattern_spec_free (class_pattern);

  return result;
}

static gchar *
finalize_method_groups_to_json (GHashTable * groups)
{
  GString * result;
  GHashTableIter iter;
  guint i;
  JsonBuilder * group;

  result = g_string_sized_new (1024);

  g_string_append_c (result, '[');

  g_hash_table_iter_init (&iter, groups);
  for (i = 0; g_hash_table_iter_next (&iter, NULL, (gpointer *) &group); i++)
  {
    JsonNode * root;
    gchar * json;

    if (i > 0)
      g_string_append_c (result, ',');

    json_builder_end_array (group);
    json_builder_end_object (group);

    root = json_builder_get_root (group);
    json = json_to_string (root, FALSE);
    g_string_append (result, json);
    g_free (json);
    json_node_unref (root);

    g_object_unref (group);
  }

  g_string_append_c (result, ']');

  return g_string_free (result, FALSE);
}

static GPatternSpec *
make_pattern_spec (const gchar * pattern,
                   jboolean ignore_case)
{
  GPatternSpec * spec;

  if (ignore_case)
  {
    gchar * str = g_utf8_strdown (pattern, -1);
    spec = g_pattern_spec_new (str);
    g_free (str);
  }
  else
  {
    spec = g_pattern_spec_new (pattern);
  }

  return spec;
}

static gchar *
class_name_from_signature (const gchar * descriptor)
{
  gchar * result, * c;

  result = g_strdup (descriptor + 1);

  for (c = result; *c != '\\0'; c++)
  {
    if (*c == '/')
      *c = '.';
  }

  c[-1] = '\\0';

  return result;
}

static gchar *
format_method_signature (const gchar * name,
                         const gchar * signature)
{
  GString * sig;
  const gchar * cursor;
  gint arg_index;

  sig = g_string_sized_new (128);

  g_string_append (sig, name);

  cursor = signature;
  arg_index = -1;
  while (TRUE)
  {
    const gchar c = *cursor;

    if (c == '(')
    {
      g_string_append_c (sig, c);
      cursor++;
      arg_index = 0;
    }
    else if (c == ')')
    {
      g_string_append_c (sig, c);
      cursor++;
      break;
    }
    else
    {
      if (arg_index >= 1)
        g_string_append (sig, ", ");

      append_type (sig, &cursor);

      if (arg_index != -1)
        arg_index++;
    }
  }

  g_string_append (sig, ": ");
  append_type (sig, &cursor);

  return g_string_free (sig, FALSE);
}

static void
append_type (GString * output,
             const gchar ** type)
{
  const gchar * cursor = *type;

  switch (*cursor)
  {
    case 'Z':
      g_string_append (output, "boolean");
      cursor++;
      break;
    case 'B':
      g_string_append (output, "byte");
      cursor++;
      break;
    case 'C':
      g_string_append (output, "char");
      cursor++;
      break;
    case 'S':
      g_string_append (output, "short");
      cursor++;
      break;
    case 'I':
      g_string_append (output, "int");
      cursor++;
      break;
    case 'J':
      g_string_append (output, "long");
      cursor++;
      break;
    case 'F':
      g_string_append (output, "float");
      cursor++;
      break;
    case 'D':
      g_string_append (output, "double");
      cursor++;
      break;
    case 'V':
      g_string_append (output, "void");
      cursor++;
      break;
    case 'L':
    {
      gchar ch;

      cursor++;
      for (; (ch = *cursor) != ';'; cursor++)
      {
        g_string_append_c (output, (ch != '/') ? ch : '.');
      }
      cursor++;

      break;
    }
    case '[':
      *type = cursor + 1;
      append_type (output, type);
      g_string_append (output, "[]");
      return;
    default:
      g_string_append (output, "BUG");
      cursor++;
  }

  *type = cursor;
}

void
dealloc (gpointer mem)
{
  g_free (mem);
}

static gpointer
read_art_array (gpointer object_base,
                guint field_offset,
                guint length_size,
                guint * length)
{
  gpointer result, header;
  guint n;

  header = GSIZE_TO_POINTER (*(guint64 *) (object_base + field_offset));
  if (header != NULL)
  {
    result = header + length_size;
    if (length_size == sizeof (guint32))
      n = *(guint32 *) header;
    else
      n = *(guint64 *) header;
  }
  else
  {
    result = NULL;
    n = 0;
  }

  if (length != NULL)
    *length = n;

  return result;
}

static void
std_string_destroy (StdString * str)
{
  if ((str->l.capacity & 1) != 0)
    art_api.free (str->l.data);
}

static gchar *
std_string_c_str (StdString * self)
{
  if ((self->l.capacity & 1) != 0)
    return self->l.data;

  return self->s.data;
}
`,Ad=/(.+)!([^/]+)\/?([isu]+)?/,Ee=null,Uo=null,He=class t{static build(e,n){return Do(n),Uo(e,n,r=>new t(Ee.new(e,r,n)))}static enumerateMethods(e,n,r){Do(r);let o=e.match(Ad);if(o===null)throw new Error("Invalid query; format is: class!method -- see documentation of Java.enumerateMethods(query) for details");let s=Memory.allocUtf8String(o[1]),i=Memory.allocUtf8String(o[2]),c=!1,a=!1,l=!1,d=o[3];d!==void 0&&(c=d.indexOf("s")!==-1,a=d.indexOf("i")!==-1,l=d.indexOf("u")!==-1);let f;if(n.jvmti!==null){let p=Ee.enumerateMethodsJvm(s,i,nt(c),nt(a),nt(l),r);try{f=JSON.parse(p.readUtf8String()).map(u=>{let m=ptr(u.loader);return u.loader=m.isNull()?null:m,u})}finally{Ee.dealloc(p)}}else ve(r.vm,r,p=>{let u=Ee.enumerateMethodsArt(s,i,nt(c),nt(a),nt(l));try{let m=n["art::JavaVMExt::AddGlobalRef"],{vm:h}=n;f=JSON.parse(u.readUtf8String()).map(_=>{let g=_.loader;return _.loader=g!==0?m(h,p,ptr(g)):null,_})}finally{Ee.dealloc(u)}});return f}constructor(e){this.handle=e}has(e){return Ee.has(this.handle,Memory.allocUtf8String(e))!==0}find(e){return Ee.find(this.handle,Memory.allocUtf8String(e)).readUtf8String()}list(){let e=Ee.list(this.handle);try{return JSON.parse(e.readUtf8String())}finally{Ee.dealloc(e)}}};function Do(t){Ee===null&&(Ee=Nd(t),Uo=Cd(Ee,t.vm))}function Nd(t){let e=St(),{jvmti:n=null}=e,{pointerSize:r}=Process,o=8,s=r,i=7*r,c=40+5*r,a=o+s+i+c,d=Memory.alloc(a),f=d.add(o),p=f.add(s),{getDeclaredMethods:u,getDeclaredFields:m}=t.javaLangClass(),h=t.javaLangReflectMethod(),_=t.javaLangReflectField(),g=p;[n!==null?n:NULL,u,m,h.getName,h.getModifiers,_.getName,_.getModifiers].forEach(k=>{g=g.writePointer(k).add(r)});let v=p.add(i),{vm:A}=t;if(e.flavor==="art"){let k;if(n!==null)k=[0,0,0,0];else{let O=Xn(A).offset;k=[O.ifields,O.methods,O.sfields,O.copiedMethodsOffset]}let M=ge(A),S=Kt(A),T=v;[1,...k,M.size,M.offset.accessFlags,S.size,S.offset.accessFlags,4294967295].forEach(O=>{T=T.writeUInt(O).add(4)}),[e.artClassLinker.address,e["art::ClassLinker::VisitClasses"],e["art::mirror::Class::GetDescriptor"],e["art::ArtMethod::PrettyMethod"],Process.getModuleByName("libc.so").getExportByName("free")].forEach((O,w)=>{O===void 0&&(O=NULL),T=T.writePointer(O).add(r)})}let C=new CModule(Id,{lock:d,models:f,java_api:p,art_api:v}),x={exceptions:"propagate"},P={exceptions:"propagate",scheduling:"exclusive"};return{handle:C,new:new NativeFunction(C.model_new,"pointer",["pointer","pointer","pointer"],x),has:new NativeFunction(C.model_has,"bool",["pointer","pointer"],P),find:new NativeFunction(C.model_find,"pointer",["pointer","pointer"],P),list:new NativeFunction(C.model_list,"pointer",["pointer"],P),enumerateMethodsArt:new NativeFunction(C.enumerate_methods_art,"pointer",["pointer","pointer","bool","bool","bool"],x),enumerateMethodsJvm:new NativeFunction(C.enumerate_methods_jvm,"pointer",["pointer","pointer","bool","bool","bool","pointer"],x),dealloc:new NativeFunction(C.dealloc,"void",["pointer"],P)}}function Cd(t,e){let n=St();if(n.flavor!=="art")return Td;let r=n["art::JavaVMExt::DecodeGlobal"];return function(o,s,i){let c;return ve(e,s,a=>{let l=r(e,a,o);c=i(l)}),c}}function Td(t,e,n){return n(NULL)}function nt(t){return t?1:0}var wt=class{constructor(e,n){this.items=new Map,this.capacity=e,this.destroy=n}dispose(e){let{items:n,destroy:r}=this;n.forEach(o=>{r(o,e)}),n.clear()}get(e){let{items:n}=this,r=n.get(e);return r!==void 0&&(n.delete(e),n.set(e,r)),r}set(e,n,r){let{items:o}=this,s=o.get(e);if(s!==void 0)o.delete(e),this.destroy(s,r);else if(o.size===this.capacity){let i=o.keys().next().value,c=o.get(i);o.delete(i),this.destroy(c,r)}o.set(e,n)}};var Le=ai(is(),1),At=1,Cr=256,as=65536,au=305419896,cs=32,ls=12,ds=8,us=8,fs=4,ps=4,hs=12,cu=0,lu=1,du=2,uu=3,fu=4,pu=5,hu=6,mu=4096,_u=4097,gu=4099,yu=8192,bu=8193,vu=8194,Eu=8195,Su=8196,wu=8198,Iu=24,Au=28,Nu=2,Cu=24,ms=Le.Buffer.from([3,0,7,14,0]),Ar="Ldalvik/annotation/Throws;",Tu=Le.Buffer.from([0]);function Lu(t){let e=new Tr,n=Object.assign({},t);return e.addClass(n),e.build()}var Tr=class{constructor(){this.classes=[]}addClass(e){this.classes.push(e)}build(){let e=xu(this.classes),{classes:n,interfaces:r,fields:o,methods:s,protos:i,parameters:c,annotationDirectories:a,annotationSets:l,throwsAnnotations:d,types:f,strings:p}=e,u=0,m=0,h=8,_=12,g=20,v=112;u+=v;let A=u,C=p.length*ps;u+=C;let x=u,P=f.length*fs;u+=P;let k=u,M=i.length*ls;u+=M;let S=u,T=o.length*ds;u+=T;let O=u,w=s.length*us;u+=w;let j=u,D=n.length*cs;u+=D;let B=u,F=l.map(N=>{let R=u;return N.offset=R,u+=4+N.items.length*4,R}),V=n.reduce((N,R)=>(R.classData.constructorMethods.forEach(Z=>{let[,W,q]=Z;(W&Cr)===0&&q>=0&&(Z.push(u),N.push({offset:u,superConstructor:q}),u+=Cu)}),N),[]);a.forEach(N=>{N.offset=u,u+=16+N.methods.length*8});let ee=r.map(N=>{u=Nr(u,4);let R=u;return N.offset=R,u+=4+2*N.types.length,R}),ne=c.map(N=>{u=Nr(u,4);let R=u;return N.offset=R,u+=4+2*N.types.length,R}),ae=[],Y=p.map(N=>{let R=u,z=Le.Buffer.from(ye(N.length)),Z=Le.Buffer.from(N,"utf8"),W=Le.Buffer.concat([z,Z,Tu]);return ae.push(W),u+=W.length,R}),se=V.map(N=>{let R=u;return u+=ms.length,R}),X=d.map(N=>{let R=ku(N);return N.offset=u,u+=R.length,R}),re=n.map((N,R)=>{N.classData.offset=u;let z=Mu(N);return u+=z.length,z}),Ie=0,dt=0;u=Nr(u,4);let H=u,me=r.length+c.length,Me=4+(o.length>0?1:0)+2+l.length+V.length+a.length+(me>0?1:0)+1+se.length+d.length+n.length+1,Ve=4+Me*hs;u+=Ve;let Re=u-B,Ye=u,I=Le.Buffer.alloc(Ye);I.write(`dex
035`),I.writeUInt32LE(Ye,32),I.writeUInt32LE(v,36),I.writeUInt32LE(au,40),I.writeUInt32LE(Ie,44),I.writeUInt32LE(dt,48),I.writeUInt32LE(H,52),I.writeUInt32LE(p.length,56),I.writeUInt32LE(A,60),I.writeUInt32LE(f.length,64),I.writeUInt32LE(x,68),I.writeUInt32LE(i.length,72),I.writeUInt32LE(k,76),I.writeUInt32LE(o.length,80),I.writeUInt32LE(o.length>0?S:0,84),I.writeUInt32LE(s.length,88),I.writeUInt32LE(O,92),I.writeUInt32LE(n.length,96),I.writeUInt32LE(j,100),I.writeUInt32LE(Re,104),I.writeUInt32LE(B,108),Y.forEach((N,R)=>{I.writeUInt32LE(N,A+R*ps)}),f.forEach((N,R)=>{I.writeUInt32LE(N,x+R*fs)}),i.forEach((N,R)=>{let[z,Z,W]=N,q=k+R*ls;I.writeUInt32LE(z,q),I.writeUInt32LE(Z,q+4),I.writeUInt32LE(W!==null?W.offset:0,q+8)}),o.forEach((N,R)=>{let[z,Z,W]=N,q=S+R*ds;I.writeUInt16LE(z,q),I.writeUInt16LE(Z,q+2),I.writeUInt32LE(W,q+4)}),s.forEach((N,R)=>{let[z,Z,W]=N,q=O+R*us;I.writeUInt16LE(z,q),I.writeUInt16LE(Z,q+2),I.writeUInt32LE(W,q+4)}),n.forEach((N,R)=>{let{interfaces:z,annotationsDirectory:Z}=N,W=z!==null?z.offset:0,q=Z!==null?Z.offset:0,ut=0,be=j+R*cs;I.writeUInt32LE(N.index,be),I.writeUInt32LE(N.accessFlags,be+4),I.writeUInt32LE(N.superClassIndex,be+8),I.writeUInt32LE(W,be+12),I.writeUInt32LE(N.sourceFileIndex,be+16),I.writeUInt32LE(q,be+20),I.writeUInt32LE(N.classData.offset,be+24),I.writeUInt32LE(ut,be+28)}),l.forEach((N,R)=>{let{items:z}=N,Z=F[R];I.writeUInt32LE(z.length,Z),z.forEach((W,q)=>{I.writeUInt32LE(W.offset,Z+4+q*4)})}),V.forEach((N,R)=>{let{offset:z,superConstructor:Z}=N,W=1,q=1,ut=1,be=0,kt=4;I.writeUInt16LE(W,z),I.writeUInt16LE(q,z+2),I.writeUInt16LE(ut,z+4),I.writeUInt16LE(be,z+6),I.writeUInt32LE(se[R],z+8),I.writeUInt32LE(kt,z+12),I.writeUInt16LE(4208,z+16),I.writeUInt16LE(Z,z+18),I.writeUInt16LE(0,z+20),I.writeUInt16LE(14,z+22)}),a.forEach(N=>{let R=N.offset,z=0,Z=0,W=N.methods.length,q=0;I.writeUInt32LE(z,R),I.writeUInt32LE(Z,R+4),I.writeUInt32LE(W,R+8),I.writeUInt32LE(q,R+12),N.methods.forEach((ut,be)=>{let kt=R+16+be*8,[Qs,Ys]=ut;I.writeUInt32LE(Qs,kt),I.writeUInt32LE(Ys.offset,kt+4)})}),r.forEach((N,R)=>{let z=ee[R];I.writeUInt32LE(N.types.length,z),N.types.forEach((Z,W)=>{I.writeUInt16LE(Z,z+4+W*2)})}),c.forEach((N,R)=>{let z=ne[R];I.writeUInt32LE(N.types.length,z),N.types.forEach((Z,W)=>{I.writeUInt16LE(Z,z+4+W*2)})}),ae.forEach((N,R)=>{N.copy(I,Y[R])}),se.forEach(N=>{ms.copy(I,N)}),X.forEach((N,R)=>{N.copy(I,d[R].offset)}),re.forEach((N,R)=>{N.copy(I,n[R].classData.offset)}),I.writeUInt32LE(Me,H);let ce=[[cu,1,m],[lu,p.length,A],[du,f.length,x],[uu,i.length,k]];o.length>0&&ce.push([fu,o.length,S]),ce.push([pu,s.length,O]),ce.push([hu,n.length,j]),l.forEach((N,R)=>{ce.push([gu,N.items.length,F[R]])}),V.forEach(N=>{ce.push([bu,1,N.offset])}),a.forEach(N=>{ce.push([wu,1,N.offset])}),me>0&&ce.push([_u,me,ee.concat(ne)[0]]),ce.push([vu,p.length,Y[0]]),se.forEach(N=>{ce.push([Eu,1,N])}),d.forEach(N=>{ce.push([Su,1,N.offset])}),n.forEach(N=>{ce.push([yu,1,N.classData.offset])}),ce.push([mu,1,H]),ce.forEach((N,R)=>{let[z,Z,W]=N,q=H+4+R*hs;I.writeUInt16LE(z,q),I.writeUInt32LE(Z,q+4),I.writeUInt32LE(W,q+8)});let Zr=new Checksum("sha1");return Zr.update(I.slice(_+g)),Le.Buffer.from(Zr.getDigest()).copy(I,_),I.writeUInt32LE(Du(I,_),h),I}};function Mu(t){let{instanceFields:e,constructorMethods:n,virtualMethods:r}=t.classData;return Le.Buffer.from([0].concat(ye(e.length)).concat(ye(n.length)).concat(ye(r.length)).concat(e.reduce((s,[i,c])=>s.concat(ye(i)).concat(ye(c)),[])).concat(n.reduce((s,[i,c,,a])=>s.concat(ye(i)).concat(ye(c)).concat(ye(a||0)),[])).concat(r.reduce((s,[i,c])=>s.concat(ye(i)).concat(ye(c)).concat([0]),[])))}function ku(t){let{thrownTypes:e}=t;return Le.Buffer.from([Nu].concat(ye(t.type)).concat([1]).concat(ye(t.value)).concat([Au,e.length]).concat(e.reduce((n,r)=>(n.push(Iu,r),n),[])))}function xu(t){let e=new Set,n=new Set,r={},o=[],s=[],i={},c=new Set,a=new Set;t.forEach(w=>{let{name:j,superClass:D,sourceFileName:B}=w;e.add("this"),e.add(j),n.add(j),e.add(D),n.add(D),e.add(B),w.interfaces.forEach(F=>{e.add(F),n.add(F)}),w.fields.forEach(F=>{let[V,ee]=F;e.add(V),e.add(ee),n.add(ee),o.push([w.name,ee,V])}),w.methods.some(([F])=>F==="<init>")||(w.methods.unshift(["<init>","V",[]]),c.add(j)),w.methods.forEach(F=>{let[V,ee,ne,ae=[],Y]=F;e.add(V);let se=l(ee,ne),X=null;if(ae.length>0){let re=ae.slice();re.sort(),X=re.join("|");let Ie=i[X];Ie===void 0&&(Ie={id:X,types:re},i[X]=Ie),e.add(Ar),n.add(Ar),ae.forEach(dt=>{e.add(dt),n.add(dt)}),e.add("value")}if(s.push([w.name,se,V,X,Y]),V==="<init>"){a.add(j+"|"+se);let re=D+"|"+se;c.has(j)&&!a.has(re)&&(s.push([D,se,V,null,0]),a.add(re))}})});function l(w,j){let D=[w].concat(j),B=D.join("|");if(r[B]!==void 0)return B;e.add(w),n.add(w),j.forEach(V=>{e.add(V),n.add(V)});let F=D.map(Fu).join("");return e.add(F),r[B]=[B,F,w,j],B}let d=Array.from(e);d.sort();let f=d.reduce((w,j,D)=>(w[j]=D,w),{}),p=Array.from(n).map(w=>f[w]);p.sort(_s);let u=p.reduce((w,j,D)=>(w[d[j]]=D,w),{}),m=Object.keys(r).map(w=>r[w]);m.sort(Pu);let h={},_=m.map(w=>{let[,j,D,B]=w,F;if(B.length>0){let V=B.join("|");F=h[V],F===void 0&&(F={types:B.map(ee=>u[ee]),offset:-1},h[V]=F)}else F=null;return[f[j],u[D],F]}),g=m.reduce((w,j,D)=>{let[B]=j;return w[B]=D,w},{}),v=Object.keys(h).map(w=>h[w]),A=o.map(w=>{let[j,D,B]=w;return[u[j],u[D],f[B]]});A.sort(ju);let C=s.map(w=>{let[j,D,B,F,V]=w;return[u[j],g[D],f[B],F,V]});C.sort(Ru);let x=Object.keys(i).map(w=>i[w]).map(w=>({id:w.id,type:u[Ar],value:f.value,thrownTypes:w.types.map(j=>u[j]),offset:-1})),P=x.map(w=>({id:w.id,items:[w],offset:-1})),k=P.reduce((w,j,D)=>(w[j.id]=D,w),{}),M={},S=[],T=t.map(w=>{let j=u[w.name],D=At,B=u[w.superClass],F,V=w.interfaces.map(H=>u[H]);if(V.length>0){V.sort(_s);let H=V.join("|");F=M[H],F===void 0&&(F={types:V,offset:-1},M[H]=F)}else F=null;let ee=f[w.sourceFileName],ne=C.reduce((H,me,Me)=>{let[Ve,Re,Ye,I,ce]=me;return Ve===j&&H.push([Me,Ye,I,Re,ce]),H},[]),ae=null,Y=ne.filter(([,,H])=>H!==null).map(([H,,me])=>[H,P[k[me]]]);Y.length>0&&(ae={methods:Y,offset:-1},S.push(ae));let se=A.reduce((H,me,Me)=>{let[Ve]=me;return Ve===j&&H.push([Me>0?1:0,At]),H},[]),X=f["<init>"],re=ne.filter(([,H])=>H===X).map(([H,,,me])=>{if(c.has(w.name)){let Me=-1,Ve=C.length;for(let Re=0;Re!==Ve;Re++){let[Ye,I,ce]=C[Re];if(Ye===B&&ce===X&&I===me){Me=Re;break}}return[H,At|as,Me]}else return[H,At|as|Cr,-1]}),Ie=Ou(ne.filter(([,H])=>H!==X).map(([H,,,,me])=>[H,me|At|Cr]));return{index:j,accessFlags:D,superClassIndex:B,interfaces:F,sourceFileIndex:ee,annotationsDirectory:ae,classData:{instanceFields:se,constructorMethods:re,virtualMethods:Ie,offset:-1}}}),O=Object.keys(M).map(w=>M[w]);return{classes:T,interfaces:O,fields:A,methods:C,protos:_,parameters:v,annotationDirectories:S,annotationSets:P,throwsAnnotations:x,types:p,strings:d}}function Ou(t){let e=0;return t.map(([n,r],o)=>{let s;return o===0?s=[n,r]:s=[n-e,r],e=n,s})}function _s(t,e){return t-e}function Pu(t,e){let[,,n,r]=t,[,,o,s]=e;if(n<o)return-1;if(n>o)return 1;let i=r.join("|"),c=s.join("|");return i<c?-1:i>c?1:0}function ju(t,e){let[n,r,o]=t,[s,i,c]=e;return n!==s?n-s:o!==c?o-c:r-i}function Ru(t,e){let[n,r,o]=t,[s,i,c]=e;return n!==s?n-s:o!==c?o-c:r-i}function Fu(t){let e=t[0];return e==="L"||e==="["?"L":t}function ye(t){if(t<=127)return[t];let e=[],n=!1;do{let r=t&127;t>>=7,n=t!==0,n&&(r|=128),e.push(r)}while(n);return e}function Nr(t,e){let n=t%e;return n===0?t:t+e-n}function Du(t,e){let n=1,r=0,o=t.length;for(let s=e;s<o;s++)n=(n+t[s])%65521,r=(r+n)%65521;return(r<<16|n)>>>0}var gs=Lu;var Uu=1,Lr=null,ys=null;function bs(t){Lr=t}function Mr(t,e,n){let r=at(t);return r===null&&(t.indexOf("[")===0?r=kr(t,e,n):(t[0]==="L"&&t[t.length-1]===";"&&(t=t.substring(1,t.length-1)),r=zu(t,e,n))),Object.assign({className:t},r)}var vs={boolean:{name:"Z",type:"uint8",size:1,byteSize:1,defaultValue:!1,isCompatible(t){return typeof t=="boolean"},fromJni(t){return!!t},toJni(t){return t?1:0},read(t){return t.readU8()},write(t,e){t.writeU8(e)},toString(){return this.name}},byte:{name:"B",type:"int8",size:1,byteSize:1,defaultValue:0,isCompatible(t){return Number.isInteger(t)&&t>=-128&&t<=127},fromJni:we,toJni:we,read(t){return t.readS8()},write(t,e){t.writeS8(e)},toString(){return this.name}},char:{name:"C",type:"uint16",size:1,byteSize:2,defaultValue:0,isCompatible(t){if(typeof t!="string"||t.length!==1)return!1;let e=t.charCodeAt(0);return e>=0&&e<=65535},fromJni(t){return String.fromCharCode(t)},toJni(t){return t.charCodeAt(0)},read(t){return t.readU16()},write(t,e){t.writeU16(e)},toString(){return this.name}},short:{name:"S",type:"int16",size:1,byteSize:2,defaultValue:0,isCompatible(t){return Number.isInteger(t)&&t>=-32768&&t<=32767},fromJni:we,toJni:we,read(t){return t.readS16()},write(t,e){t.writeS16(e)},toString(){return this.name}},int:{name:"I",type:"int32",size:1,byteSize:4,defaultValue:0,isCompatible(t){return Number.isInteger(t)&&t>=-2147483648&&t<=2147483647},fromJni:we,toJni:we,read(t){return t.readS32()},write(t,e){t.writeS32(e)},toString(){return this.name}},long:{name:"J",type:"int64",size:2,byteSize:8,defaultValue:0,isCompatible(t){return typeof t=="number"||t instanceof Int64},fromJni:we,toJni:we,read(t){return t.readS64()},write(t,e){t.writeS64(e)},toString(){return this.name}},float:{name:"F",type:"float",size:1,byteSize:4,defaultValue:0,isCompatible(t){return typeof t=="number"},fromJni:we,toJni:we,read(t){return t.readFloat()},write(t,e){t.writeFloat(e)},toString(){return this.name}},double:{name:"D",type:"double",size:2,byteSize:8,defaultValue:0,isCompatible(t){return typeof t=="number"},fromJni:we,toJni:we,read(t){return t.readDouble()},write(t,e){t.writeDouble(e)},toString(){return this.name}},void:{name:"V",type:"void",size:0,byteSize:0,defaultValue:void 0,isCompatible(t){return t===void 0},fromJni(){},toJni(){return NULL},toString(){return this.name}}},Bu=new Set(Object.values(vs).map(t=>t.name));function at(t){let e=vs[t];return e!==void 0?e:null}function zu(t,e,n){let r=n._types[e?1:0],o=r[t];return o!==void 0||(t==="java.lang.Object"?o=Vu(n):o=Ju(t,e,n),r[t]=o),o}function Vu(t){return{name:"Ljava/lang/Object;",type:"pointer",size:1,defaultValue:NULL,isCompatible(e){return e===null?!0:e===void 0?!1:e.$h instanceof NativePointer?!0:typeof e=="string"},fromJni(e,n,r){return e.isNull()?null:t.cast(e,t.use("java.lang.Object"),r)},toJni(e,n){return e===null?NULL:typeof e=="string"?n.newStringUtf(e):e.$h}}}function Ju(t,e,n){let r=null,o=null,s=null;function i(){return r===null&&(r=n.use(t).class),r}function c(l){let d=i();return o===null&&(o=d.isInstance.overload("java.lang.Object")),o.call(d,l)}function a(){if(s===null){let l=i();s=n.use("java.lang.String").class.isAssignableFrom(l)}return s}return{name:We(t),type:"pointer",size:1,defaultValue:NULL,isCompatible(l){return l===null?!0:l===void 0?!1:l.$h instanceof NativePointer?c(l):typeof l=="string"&&a()},fromJni(l,d,f){return l.isNull()?null:a()&&e?d.stringFromJni(l):n.cast(l,n.use(t),f)},toJni(l,d){return l===null?NULL:typeof l=="string"?d.newStringUtf(l):l.$h},toString(){return this.name}}}var Gu=[["Z","boolean"],["B","byte"],["C","char"],["D","double"],["F","float"],["I","int"],["J","long"],["S","short"]].reduce((t,[e,n])=>(t["["+e]=$u("["+e,n),t),{});function $u(t,e){let n=b.prototype,r=Ku(e),o={typeName:e,newArray:n["new"+r+"Array"],setRegion:n["set"+r+"ArrayRegion"],getElements:n["get"+r+"ArrayElements"],releaseElements:n["release"+r+"ArrayElements"]};return{name:t,type:"pointer",size:1,defaultValue:NULL,isCompatible(s){return Wu(s,e)},fromJni(s,i,c){return Zu(s,o,i,c)},toJni(s,i){return qu(s,o,i)}}}function kr(t,e,n){let r=Gu[t];if(r!==void 0)return r;if(t.indexOf("[")!==0)throw new Error("Unsupported type: "+t);let o=t.substring(1),s=Mr(o,e,n),i=0,c=o.length;for(;i!==c&&o[i]==="[";)i++;o=o.substring(i),o[0]==="L"&&o[o.length-1]===";"&&(o=o.substring(1,o.length-1));let a=o.replace(/\./g,"/");Bu.has(a)?a="[".repeat(i)+a:a="[".repeat(i)+"L"+a+";";let l="["+a;return o="[".repeat(i)+o,{name:t.replace(/\./g,"/"),type:"pointer",size:1,defaultValue:NULL,isCompatible(d){return d===null?!0:typeof d!="object"||d.length===void 0?!1:d.every(function(f){return s.isCompatible(f)})},fromJni(d,f,p){if(d.isNull())return null;let u=[],m=f.getArrayLength(d);for(let h=0;h!==m;h++){let _=f.getObjectArrayElement(d,h);try{u.push(s.fromJni(_,f))}finally{f.deleteLocalRef(_)}}try{u.$w=n.cast(d,n.use(l),p)}catch{n.use("java.lang.reflect.Array").newInstance(n.use(o).class,0),u.$w=n.cast(d,n.use(l),p)}return u.$dispose=Hu,u},toJni(d,f){if(d===null)return NULL;if(!(d instanceof Array))throw new Error("Expected an array");let p=d.$w;if(p!==void 0)return p.$h;let u=d.length,h=n.use(o).$borrowClassHandle(f);try{let _=f.newObjectArray(u,h.value,NULL);f.throwIfExceptionPending();for(let g=0;g!==u;g++){let v=s.toJni(d[g],f);try{f.setObjectArrayElement(_,g,v)}finally{s.type==="pointer"&&f.getObjectRefType(v)===Uu&&f.deleteLocalRef(v)}f.throwIfExceptionPending()}return _}finally{h.unref(f)}}}}function Hu(){let t=this.length;for(let e=0;e!==t;e++){let n=this[e];if(n===null)continue;let r=n.$dispose;if(r===void 0)break;r.call(n)}this.$w.$dispose()}function Zu(t,e,n,r){if(t.isNull())return null;let o=at(e.typeName),s=n.getArrayLength(t);return new rn(t,e,o,s,n,r)}function qu(t,e,n){if(t===null)return NULL;let r=t.$h;if(r!==void 0)return r;let o=t.length,s=at(e.typeName),i=e.newArray.call(n,o);if(i.isNull())throw new Error("Unable to construct array");if(o>0){let c=s.byteSize,a=s.write,l=s.toJni,d=Memory.alloc(o*s.byteSize);for(let f=0;f!==o;f++)a(d.add(f*c),l(t[f]));e.setRegion.call(n,i,0,o,d),n.throwIfExceptionPending()}return i}function Wu(t,e){if(t===null)return!0;if(t instanceof rn)return t.$s.typeName===e;if(!(typeof t=="object"&&t.length!==void 0))return!1;let r=at(e);return Array.prototype.every.call(t,o=>r.isCompatible(o))}function rn(t,e,n,r,o,s=!0){if(s){let i=o.newGlobalRef(t);this.$h=i,this.$r=Script.bindWeak(this,o.vm.makeHandleDestructor(i))}else this.$h=t,this.$r=null;return this.$s=e,this.$t=n,this.length=r,new Proxy(this,ys)}ys={has(t,e){return e in t?!0:t.tryParseIndex(e)!==null},get(t,e,n){let r=t.tryParseIndex(e);return r===null?t[e]:t.readElement(r)},set(t,e,n,r){let o=t.tryParseIndex(e);return o===null?(t[e]=n,!0):(t.writeElement(o,n),!0)},ownKeys(t){let e=[],{length:n}=t;for(let r=0;r!==n;r++){let o=r.toString();e.push(o)}return e.push("length"),e},getOwnPropertyDescriptor(t,e){return t.tryParseIndex(e)!==null?{writable:!0,configurable:!0,enumerable:!0}:Object.getOwnPropertyDescriptor(t,e)}};Object.defineProperties(rn.prototype,{$dispose:{enumerable:!0,value(){let t=this.$r;t!==null&&(this.$r=null,Script.unbindWeak(t))}},$clone:{value(t){return new rn(this.$h,this.$s,this.$t,this.length,t)}},tryParseIndex:{value(t){if(typeof t=="symbol")return null;let e=parseInt(t);return isNaN(e)||e<0||e>=this.length?null:e}},readElement:{value(t){return this.withElements(e=>{let n=this.$t;return n.fromJni(n.read(e.add(t*n.byteSize)))})}},writeElement:{value(t,e){let{$h:n,$s:r,$t:o}=this,s=Lr.getEnv(),i=Memory.alloc(o.byteSize);o.write(i,o.toJni(e)),r.setRegion.call(s,n,t,1,i)}},withElements:{value(t){let{$h:e,$s:n}=this,r=Lr.getEnv(),o=n.getElements.call(r,e);if(o.isNull())throw new Error("Unable to get array elements");try{return t(o)}finally{n.releaseElements.call(r,e,o)}}},toJSON:{value(){let{length:t,$t:e}=this,{byteSize:n,fromJni:r,read:o}=e;return this.withElements(s=>{let i=[];for(let c=0;c!==t;c++){let a=r(o(s.add(c*n)));i.push(a)}return i})}},toString:{value(){return this.toJSON().toString()}}});function We(t){return"L"+t.replace(/\./g,"/")+";"}function Ku(t){return t.charAt(0).toUpperCase()+t.slice(1)}function we(t){return t}var Qu=4,{ensureClassInitialized:Es,makeMethodMangler:Cs}=Yt,Yu=8,Pr=1,Ct=2,Pe=3,xr=1,jr=2,on=1,Ts=2,Ss=Symbol("PENDING_USE"),ws="/data/local/tmp",{getCurrentThreadId:an,pointerSize:Nt}=Process,ue={state:"empty",factories:[],loaders:null,Integer:null},$=null,Q=null,Ls=null,Ms=null,ks=null,xs=null,Os=null,Is=null,Or=null,lt=new Map,Ue=class t{static _initialize(e,n){$=e,Q=n,Ls=n.flavor==="art",n.flavor==="jvm"&&(Es=Oo,Cs=jo)}static _disposeAll(e){ue.factories.forEach(n=>{n._dispose(e)})}static get(e){let n=bf(),r=n.factories[0];if(e===null)return r;let o=n.loaders.get(e);if(o!==null){let i=r.cast(o,n.Integer);return n.factories[i.intValue()]}let s=new t;return s.loader=e,s.cacheDir=r.cacheDir,Dr(s,e),s}constructor(){this.cacheDir=ws,this.codeCacheDir=ws+"/dalvik-cache",this.tempFileNaming={prefix:"frida",suffix:""},this._classes={},this._classHandles=new wt(10,ef),this._patchedMethods=new Set,this._loader=null,this._types=[{},{}],ue.factories.push(this)}_dispose(e){Array.from(this._patchedMethods).forEach(n=>{n.implementation=null}),this._patchedMethods.clear(),sr(),this._classHandles.dispose(e),this._classes={}}get loader(){return this._loader}set loader(e){let n=this._loader===null&&e!==null;this._loader=e,n&&ue.state==="ready"&&this===ue.factories[0]&&Dr(this,e)}use(e,n={}){let r=n.cache!=="skip",o=r?this._getUsedClass(e):void 0;if(o===void 0)try{let s=$.getEnv(),{_loader:i}=this,c=i!==null?nf(e,i,s):tf(e);o=this._make(e,c,s)}finally{r&&this._setUsedClass(e,o)}return o}_getUsedClass(e){let n;for(;(n=this._classes[e])===Ss;)Thread.sleep(.05);return n===void 0&&(this._classes[e]=Ss),n}_setUsedClass(e,n){n!==void 0?this._classes[e]=n:delete this._classes[e]}_make(e,n,r){let o=Xu(),s=Object.create(Br.prototype,{[Symbol.for("n")]:{value:e},$n:{get(){return this[Symbol.for("n")]}},[Symbol.for("C")]:{value:o},$C:{get(){return this[Symbol.for("C")]}},[Symbol.for("w")]:{value:null,writable:!0},$w:{get(){return this[Symbol.for("w")]},set(a){this[Symbol.for("w")]=a}},[Symbol.for("_s")]:{writable:!0},$_s:{get(){return this[Symbol.for("_s")]},set(a){this[Symbol.for("_s")]=a}},[Symbol.for("c")]:{value:[null]},$c:{get(){return this[Symbol.for("c")]}},[Symbol.for("m")]:{value:new Map},$m:{get(){return this[Symbol.for("m")]}},[Symbol.for("l")]:{value:null,writable:!0},$l:{get(){return this[Symbol.for("l")]},set(a){this[Symbol.for("l")]=a}},[Symbol.for("gch")]:{value:n},$gch:{get(){return this[Symbol.for("gch")]}},[Symbol.for("f")]:{value:this},$f:{get(){return this[Symbol.for("f")]}}});o.prototype=s;let i=new o(null);s[Symbol.for("w")]=i,s.$w=i;let c=i.$borrowClassHandle(r);try{let a=c.value;Es(r,a),s.$l=He.build(a,r)}finally{c.unref(r)}return i}retain(e){let n=$.getEnv();return e.$clone(n)}cast(e,n,r){let o=$.getEnv(),s=e.$h;s===void 0&&(s=e);let i=n.$borrowClassHandle(o);try{if(!o.isInstanceOf(s,i.value))throw new Error(`Cast from '${o.getObjectClassName(s)}' to '${n.$n}' isn't possible`)}finally{i.unref(o)}let c=n.$C;return new c(s,on,o,r)}wrap(e,n,r){let o=n.$C,s=new o(e,on,r,!1);return s.$r=Script.bindWeak(s,$.makeHandleDestructor(e)),s}array(e,n){let r=$.getEnv(),o=at(e);o!==null&&(e=o.name);let s=kr("["+e,!1,this),i=s.toJni(n,r);return s.fromJni(i,r,!0)}registerClass(e){let n=$.getEnv(),r=[];try{let o=this.use("java.lang.Class"),s=n.javaLangReflectMethod(),i=n.vaMethod("pointer",[]),c=e.name,a=e.implements||[],l=e.superClass||this.use("java.lang.Object"),d=[],f=[],p={name:We(c),sourceFileName:Ef(c),superClass:We(l.$n),interfaces:a.map(S=>We(S.$n)),fields:d,methods:f},u=a.slice();a.forEach(S=>{Array.prototype.slice.call(S.class.getInterfaces()).forEach(T=>{let O=this.cast(T,o).getCanonicalName();u.push(this.use(O))})});let m=e.fields||{};Object.getOwnPropertyNames(m).forEach(S=>{let T=this._getType(m[S]);d.push([S,T.name])});let h={},_={};u.forEach(S=>{let T=S.$borrowClassHandle(n);r.push(T);let O=T.value;S.$ownMembers.filter(w=>S[w].overloads!==void 0).forEach(w=>{let j=S[w],D=j.overloads,B=D.map(F=>As(w,F.returnType,F.argumentTypes));h[w]=[j,B,O],D.forEach((F,V)=>{let ee=B[V];_[ee]=[F,O]})})});let g=e.methods||{},A=Object.keys(g).reduce((S,T)=>{let O=g[T],w=T==="$init"?"<init>":T;return O instanceof Array?S.push(...O.map(j=>[w,j])):S.push([w,O]),S},[]),C=[];A.forEach(([S,T])=>{let O=Pe,w,j,D=[],B;if(typeof T=="function"){let ne=h[S];if(ne!==void 0&&Array.isArray(ne)){let[ae,Y,se]=ne;if(Y.length>1)throw new Error(`More than one overload matching '${S}': signature must be specified`);delete _[Y[0]];let X=ae.overloads[0];O=X.type,w=X.returnType,j=X.argumentTypes,B=T;let re=n.toReflectedMethod(se,X.handle,0),Ie=i(n.handle,re,s.getGenericExceptionTypes);D=Ur(n,Ie).map(We),n.deleteLocalRef(Ie),n.deleteLocalRef(re)}else w=this._getType("void"),j=[],B=T}else{if(T.isStatic&&(O=Ct),w=this._getType(T.returnType||"void"),j=(T.argumentTypes||[]).map(Y=>this._getType(Y)),B=T.implementation,typeof B!="function")throw new Error("Expected a function implementation for method: "+S);let ne=As(S,w,j),ae=_[ne];if(ae!==void 0){let[Y,se]=ae;delete _[ne],O=Y.type,w=Y.returnType,j=Y.argumentTypes;let X=n.toReflectedMethod(se,Y.handle,0),re=i(n.handle,X,s.getGenericExceptionTypes);D=Ur(n,re).map(We),n.deleteLocalRef(re),n.deleteLocalRef(X)}}let F=w.name,V=j.map(ne=>ne.name),ee="("+V.join("")+")"+F;f.push([S,F,V,D,O===Ct?Yu:0]),C.push([S,ee,O,w,j,B])});let x=Object.keys(_);if(x.length>0)throw new Error("Missing implementation for: "+x.join(", "));let P=sn.fromBuffer(gs(p),this);try{P.load()}finally{P.file.delete()}let k=this.use(e.name),M=A.length;if(M>0){let S=3*Nt,T=Memory.alloc(M*S),O=[],w=[];C.forEach(([B,F,V,ee,ne,ae],Y)=>{let se=Memory.allocUtf8String(B),X=Memory.allocUtf8String(F),re=Ps(B,k,V,ee,ne,ae);T.add(Y*S).writePointer(se),T.add(Y*S+Nt).writePointer(X),T.add(Y*S+2*Nt).writePointer(re),w.push(se,X),O.push(re)});let j=k.$borrowClassHandle(n);r.push(j);let D=j.value;n.registerNatives(D,T,M),n.throwIfExceptionPending(),k.$nativeMethods=O}return k}finally{r.forEach(o=>{o.unref(n)})}}choose(e,n){let r=$.getEnv(),{flavor:o}=Q;if(o==="jvm")this._chooseObjectsJvm(e,r,n);else if(o==="art"){let s=Q["art::gc::Heap::VisitObjects"]===void 0;if(s&&Q["art::gc::Heap::GetInstances"]===void 0)return this._chooseObjectsJvm(e,r,n);ve($,r,i=>{s?this._chooseObjectsArtPreA12(e,r,i,n):this._chooseObjectsArtLegacy(e,r,i,n)})}else this._chooseObjectsDalvik(e,r,n)}_chooseObjectsJvm(e,n,r){let o=this.use(e),{jvmti:s}=Q,i=1,c=3,a=o.$borrowClassHandle(n),l=int64(a.value.toString());try{let d=new NativeCallback((g,v,A,C)=>(A.writeS64(l),i),"int",["int64","int64","pointer","pointer"]);s.iterateOverInstancesOfClass(a.value,c,d,a.value);let f=Memory.alloc(8);f.writeS64(l);let p=Memory.alloc(Qu),u=Memory.alloc(Nt);s.getObjectsWithTags(1,f,p,u,NULL);let m=p.readS32(),h=u.readPointer(),_=[];for(let g=0;g!==m;g++)_.push(h.add(g*Nt).readPointer());s.deallocate(h);try{for(let g of _){let v=this.cast(g,o);if(r.onMatch(v)==="stop")break}r.onComplete()}finally{_.forEach(g=>{n.deleteLocalRef(g)})}}finally{a.unref(n)}}_chooseObjectsArtPreA12(e,n,r,o){let s=this.use(e),i=bt.$new(r,$),c,a=s.$borrowClassHandle(n);try{let p=Q["art::JavaVMExt::DecodeGlobal"](Q.vm,r,a.value);c=i.newHandle(p)}finally{a.unref(n)}let l=0,d=yt.$new();Q["art::gc::Heap::GetInstances"](Q.artHeap,i,c,l,d);let f=d.handles.map(p=>n.newGlobalRef(p));d.$delete(),i.$delete();try{for(let p of f){let u=this.cast(p,s);if(o.onMatch(u)==="stop")break}o.onComplete()}finally{f.forEach(p=>{n.deleteGlobalRef(p)})}}_chooseObjectsArtLegacy(e,n,r,o){let s=this.use(e),i=[],c=Q["art::JavaVMExt::AddGlobalRef"],a=Q.vm,l,d=s.$borrowClassHandle(n);try{l=Q["art::JavaVMExt::DecodeGlobal"](a,r,d.value).toInt32()}finally{d.unref(n)}let f=ur(l,p=>{i.push(c(a,r,p))});Q["art::gc::Heap::VisitObjects"](Q.artHeap,f,NULL);try{for(let p of i){let u=this.cast(p,s);if(o.onMatch(u)==="stop")break}}finally{i.forEach(p=>{n.deleteGlobalRef(p)})}o.onComplete()}_chooseObjectsDalvik(e,n,r){let o=this.use(e);if(Q.addLocalReference===null){let i=Process.getModuleByName("libdvm.so"),c;switch(Process.arch){case"arm":c="2d e9 f0 41 05 46 15 4e 0c 46 7e 44 11 b3 43 68";break;case"ia32":c="8d 64 24 d4 89 5c 24 1c 89 74 24 20 e8 ?? ?? ?? ?? ?? ?? ?? ?? ?? ?? 85 d2";break}Memory.scan(i.base,i.size,c,{onMatch:(a,l)=>{let d;if(Process.arch==="arm")a=a.or(1),d=new NativeFunction(a,"pointer",["pointer","pointer"]);else{let f=Memory.alloc(Process.pageSize);Memory.patchCode(f,16,p=>{let u=new X86Writer(p,{pc:f});u.putMovRegRegOffsetPtr("eax","esp",4),u.putMovRegRegOffsetPtr("edx","esp",8),u.putJmpAddress(a),u.flush()}),d=new NativeFunction(f,"pointer",["pointer","pointer"]),d._thunk=f}return Q.addLocalReference=d,$.perform(f=>{s(this,f)}),"stop"},onError(a){},onComplete(){Q.addLocalReference===null&&r.onComplete()}})}else s(this,n);function s(i,c){let{DVM_JNI_ENV_OFFSET_SELF:a}=Yt,l=c.handle.add(a).readPointer(),d,f=o.$borrowClassHandle(c);try{d=Q.dvmDecodeIndirectRef(l,f.value)}finally{f.unref(c)}let p=d.toMatchPattern(),u=Q.dvmHeapSourceGetBase(),h=Q.dvmHeapSourceGetLimit().sub(u).toInt32();Memory.scan(u,h,p,{onMatch:(_,g)=>{Q.dvmIsValidObject(_)&&$.perform(v=>{let A=v.handle.add(a).readPointer(),C,x=Q.addLocalReference(A,_);try{C=i.cast(x,o)}finally{v.deleteLocalRef(x)}if(r.onMatch(C)==="stop")return"stop"})},onError(_){},onComplete(){r.onComplete()}})}}openClassFile(e){return new sn(e,null,this)}_getType(e,n=!0){return Mr(e,n,this)}};function Xu(){return function(t,e,n,r){return Br.call(this,t,e,n,r)}}function Br(t,e,n,r=!0){if(t!==null)if(r){let o=n.newGlobalRef(t);this.$h=o,this.$r=Script.bindWeak(this,$.makeHandleDestructor(o))}else this.$h=t,this.$r=null;else this.$h=null,this.$r=null;return this.$t=e,new Proxy(this,Ms)}Ms={has(t,e){return e in t?!0:t.$has(e)},get(t,e,n){if(typeof e!="string"||e.startsWith("$")||e==="class")return t[e];let r=t.$find(e);return r!==null?r(n):t[e]},set(t,e,n,r){return t[e]=n,!0},ownKeys(t){return t.$list()},getOwnPropertyDescriptor(t,e){return Object.prototype.hasOwnProperty.call(t,e)?Object.getOwnPropertyDescriptor(t,e):{writable:!1,configurable:!0,enumerable:!0}}};Object.defineProperties(Br.prototype,{[Symbol.for("new")]:{enumerable:!1,get(){return this.$getCtor("allocAndInit")}},$new:{enumerable:!0,get(){return this[Symbol.for("new")]}},[Symbol.for("alloc")]:{enumerable:!1,value(){let t=$.getEnv(),e=this.$borrowClassHandle(t);try{let n=t.allocObject(e.value);return this.$f.cast(n,this)}finally{e.unref(t)}}},$alloc:{enumerable:!0,get(){return this[Symbol.for("alloc")]}},[Symbol.for("init")]:{enumerable:!1,get(){return this.$getCtor("initOnly")}},$init:{enumerable:!0,get(){return this[Symbol.for("init")]}},[Symbol.for("dispose")]:{enumerable:!1,value(){let t=this.$r;t!==null&&(this.$r=null,Script.unbindWeak(t)),this.$h!==null&&(this.$h=void 0)}},$dispose:{enumerable:!0,get(){return this[Symbol.for("dispose")]}},[Symbol.for("clone")]:{enumerable:!1,value(t){let e=this.$C;return new e(this.$h,this.$t,t)}},$clone:{value(t){return this[Symbol.for("clone")](t)}},[Symbol.for("class")]:{enumerable:!1,get(){let t=$.getEnv(),e=this.$borrowClassHandle(t);try{let n=this.$f;return n.cast(e.value,n.use("java.lang.Class"))}finally{e.unref(t)}}},class:{enumerable:!0,get(){return this[Symbol.for("class")]}},[Symbol.for("className")]:{enumerable:!1,get(){let t=this.$h;return t===null?this.$n:$.getEnv().getObjectClassName(t)}},$className:{enumerable:!0,get(){return this[Symbol.for("className")]}},[Symbol.for("ownMembers")]:{enumerable:!1,get(){return this.$l.list()}},$ownMembers:{enumerable:!0,get(){return this[Symbol.for("ownMembers")]}},[Symbol.for("super")]:{enumerable:!1,get(){let t=$.getEnv(),e=this.$s.$C;return new e(this.$h,Ts,t)}},$super:{enumerable:!0,get(){return this[Symbol.for("super")]}},[Symbol.for("s")]:{enumerable:!1,get(){let t=Object.getPrototypeOf(this),e=t.$_s;if(e===void 0){let n=$.getEnv(),r=this.$borrowClassHandle(n);try{let o=n.getSuperclass(r.value);if(o.isNull())e=null;else try{let s=n.getClassName(o),i=t.$f;if(e=i._getUsedClass(s),e===void 0)try{let c=rf(this);e=i._make(s,c,n)}finally{i._setUsedClass(s,e)}}finally{n.deleteLocalRef(o)}}finally{r.unref(n)}t.$_s=e}return e}},$s:{get(){return this[Symbol.for("s")]}},[Symbol.for("isSameObject")]:{enumerable:!1,value(t){return $.getEnv().isSameObject(t.$h,this.$h)}},$isSameObject:{value(t){return this[Symbol.for("isSameObject")](t)}},[Symbol.for("getCtor")]:{enumerable:!1,value(t){let e=this.$c,n=e[0];if(n===null){let r=$.getEnv(),o=this.$borrowClassHandle(r);try{n=of(o.value,this.$w,r),e[0]=n}finally{o.unref(r)}}return n[t]}},$getCtor:{value(t){return this[Symbol.for("getCtor")](t)}},[Symbol.for("borrowClassHandle")]:{enumerable:!1,value(t){let e=this.$n,n=this.$f._classHandles,r=n.get(e);return r===void 0&&(r=new zr(this.$gch(t),t),n.set(e,r,t)),r.ref()}},$borrowClassHandle:{value(t){return this[Symbol.for("borrowClassHandle")](t)}},[Symbol.for("copyClassHandle")]:{enumerable:!1,value(t){let e=this.$borrowClassHandle(t);try{return t.newLocalRef(e.value)}finally{e.unref(t)}}},$copyClassHandle:{value(t){return this[Symbol.for("copyClassHandle")](t)}},[Symbol.for("getHandle")]:{enumerable:!1,value(t){let e=this.$h;if(e===void 0)throw new Error("Wrapper is disposed; perhaps it was borrowed from a hook instead of calling Java.retain() to make a long-lived wrapper?");return e}},$getHandle:{value(t){return this[Symbol.for("getHandle")](t)}},[Symbol.for("list")]:{enumerable:!1,value(){let t=this.$s,e=t!==null?t.$list():[],n=this.$l;return Array.from(new Set(e.concat(n.list())))}},$list:{get(){return this[Symbol.for("list")]}},[Symbol.for("has")]:{enumerable:!1,value(t){if(this.$m.has(t)||this.$l.has(t))return!0;let r=this.$s;return!!(r!==null&&r.$has(t))}},$has:{value(t){return this[Symbol.for("has")](t)}},[Symbol.for("find")]:{enumerable:!1,value(t){let e=this.$m,n=e.get(t);if(n!==void 0)return n;let o=this.$l.find(t);if(o!==null){let i=$.getEnv(),c=this.$borrowClassHandle(i);try{n=sf(t,o,c.value,this.$w,i)}finally{c.unref(i)}return e.set(t,n),n}let s=this.$s;return s!==null?s.$find(t):null}},$find:{value(t){return this[Symbol.for("find")](t)}},[Symbol.for("toJSON")]:{enumerable:!1,value(){let t=this.$n;if(this.$h===null)return`<class: ${t}>`;let n=this.$className;return t===n?`<instance: ${t}>`:`<instance: ${t}, $className: ${n}>`}},toJSON:{get(){return this[Symbol.for("toJSON")]}}});function zr(t,e){this.value=e.newGlobalRef(t),e.deleteLocalRef(t),this.refs=1}zr.prototype.ref=function(){return this.refs++,this};zr.prototype.unref=function(t){--this.refs===0&&t.deleteGlobalRef(this.value)};function ef(t,e){t.unref(e)}function tf(t){let e=t.replace(/\./g,"/");return function(n){let r=an();Rs(r);try{return n.findClass(e)}finally{Fs(r)}}}function nf(t,e,n){return Or===null&&(Is=n.vaMethod("pointer",["pointer"]),Or=e.loadClass.overload("java.lang.String").handle),n=null,function(r){let o=r.newStringUtf(t),s=an();Rs(s);try{let i=Is(r.handle,e.$h,Or,o);return r.throwIfExceptionPending(),i}finally{Fs(s),r.deleteLocalRef(o)}}}function rf(t){return function(e){let n=t.$borrowClassHandle(e);try{return e.getSuperclass(n.value)}finally{n.unref(e)}}}function of(t,e,n){let{$n:r,$f:o}=e,s=vf(r),i=n.javaLangClass(),c=n.javaLangReflectConstructor(),a=n.vaMethod("pointer",[]),l=n.vaMethod("uint8",[]),d=[],f=[],p=o._getType(r,!1),u=o._getType("void",!1),m=a(n.handle,t,i.getDeclaredConstructors);try{let h=n.getArrayLength(m);if(h!==0)for(let _=0;_!==h;_++){let g,v,A=n.getObjectArrayElement(m,_);try{g=n.fromReflectedMethod(A),v=a(n.handle,A,c.getGenericParameterTypes)}finally{n.deleteLocalRef(A)}let C;try{C=Ur(n,v).map(x=>o._getType(x))}finally{n.deleteLocalRef(v)}d.push(ct(s,e,Pr,g,p,C,n)),f.push(ct(s,e,Pe,g,u,C,n))}else{if(l(n.handle,t,i.isInterface))throw new Error("cannot instantiate an interface");let g=n.javaLangObject(),v=n.getMethodId(g,"<init>","()V");d.push(ct(s,e,Pr,v,p,[],n)),f.push(ct(s,e,Pe,v,u,[],n))}}finally{n.deleteLocalRef(m)}if(f.length===0)throw new Error("no supported overloads");return{allocAndInit:Rr(d),initOnly:Rr(f)}}function sf(t,e,n,r,o){return e.startsWith("m")?af(t,e,n,r,o):_f(t,e,n,r,o)}function af(t,e,n,r,o){let{$f:s}=r,i=e.split(":").slice(1),c=o.javaLangReflectMethod(),a=o.vaMethod("pointer",[]),l=o.vaMethod("uint8",[]),d=i.map(p=>{let u=p[0]==="s"?Ct:Pe,m=ptr(p.substr(1)),h,_=[],g=o.toReflectedMethod(n,m,u===Ct?1:0);try{let v=!!l(o.handle,g,c.isVarArgs),A=a(o.handle,g,c.getGenericReturnType);o.throwIfExceptionPending();try{h=s._getType(o.getTypeName(A))}finally{o.deleteLocalRef(A)}let C=a(o.handle,g,c.getParameterTypes);try{let x=o.getArrayLength(C);for(let P=0;P!==x;P++){let k=o.getObjectArrayElement(C,P),M;try{M=v&&P===x-1?o.getArrayTypeName(k):o.getTypeName(k)}finally{o.deleteLocalRef(k)}let S=s._getType(M);_.push(S)}}finally{o.deleteLocalRef(C)}}catch{return null}finally{o.deleteLocalRef(g)}return ct(t,r,u,m,h,_,o)}).filter(p=>p!==null);if(d.length===0)throw new Error("No supported overloads");t==="valueOf"&&pf(d);let f=Rr(d);return function(p){return f}}function Rr(t){let e=cf();return Object.setPrototypeOf(e,ks),e._o=t,e}function cf(){let t=function(){return t.invoke(this,arguments)};return t}ks=Object.create(Function.prototype,{overloads:{enumerable:!0,get(){return this._o}},overload:{value(...t){let e=this._o,n=t.length,r=t.join(":");for(let o=0;o!==e.length;o++){let s=e[o],{argumentTypes:i}=s;if(i.length!==n)continue;if(i.map(a=>a.className).join(":")===r)return s}Fr(this.methodName,this.overloads,"specified argument types do not match any of:")}},methodName:{enumerable:!0,get(){return this._o[0].methodName}},holder:{enumerable:!0,get(){return this._o[0].holder}},type:{enumerable:!0,get(){return this._o[0].type}},handle:{enumerable:!0,get(){return Ke(this),this._o[0].handle}},implementation:{enumerable:!0,get(){return Ke(this),this._o[0].implementation},set(t){Ke(this),this._o[0].implementation=t}},returnType:{enumerable:!0,get(){return Ke(this),this._o[0].returnType}},argumentTypes:{enumerable:!0,get(){return Ke(this),this._o[0].argumentTypes}},canInvokeWith:{enumerable:!0,get(t){return Ke(this),this._o[0].canInvokeWith}},clone:{enumerable:!0,value(t){return Ke(this),this._o[0].clone(t)}},invoke:{value(t,e){let n=this._o,r=t.$h!==null;for(let o=0;o!==n.length;o++){let s=n[o];if(s.canInvokeWith(e)){if(s.type===Pe&&!r){let i=this.methodName;if(i==="toString")return`<class: ${t.$n}>`;throw new Error(i+": cannot call instance method without an instance")}return s.apply(t,e)}}if(this.methodName==="toString")return`<class: ${t.$n}>`;Fr(this.methodName,this.overloads,"argument types do not match any of:")}}});function As(t,e,n){return`${e.className} ${t}(${n.map(r=>r.className).join(", ")})`}function Ke(t){let e=t._o;e.length>1&&Fr(e[0].methodName,e,"has more than one overload, use .overload(<signature>) to choose from:")}function Fr(t,e,n){let o=e.slice().sort((s,i)=>s.argumentTypes.length-i.argumentTypes.length).map(s=>s.argumentTypes.length>0?".overload('"+s.argumentTypes.map(c=>c.className).join("', '")+"')":".overload()");throw new Error(`${t}(): ${n}
	${o.join(`
	`)}`)}function ct(t,e,n,r,o,s,i,c){let a=o.type,l=s.map(p=>p.type);i===null&&(i=$.getEnv());let d,f;return n===Pe?(d=i.vaMethod(a,l,c),f=i.nonvirtualVaMethod(a,l,c)):n===Ct?(d=i.staticVaMethod(a,l,c),f=d):(d=i.constructor(l,c),f=d),lf([t,e,n,r,o,s,d,f])}function lf(t){let e=df();return Object.setPrototypeOf(e,xs),e._p=t,e}function df(){let t=function(){return t.invoke(this,arguments)};return t}xs=Object.create(Function.prototype,{methodName:{enumerable:!0,get(){return this._p[0]}},holder:{enumerable:!0,get(){return this._p[1]}},type:{enumerable:!0,get(){return this._p[2]}},handle:{enumerable:!0,get(){return this._p[3]}},implementation:{enumerable:!0,get(){let t=this._r;return t!==void 0?t:null},set(t){let e=this._p,n=e[1];if(e[2]===Pr)throw new Error("Reimplementing $new is not possible; replace implementation of $init instead");let o=this._r;if(o!==void 0&&(n.$f._patchedMethods.delete(this),o._m.revert($),this._r=void 0),t!==null){let[s,i,c,a,l,d]=e,f=Ps(s,i,c,l,d,t,this),p=Cs(a);f._m=p,this._r=f,p.replace(f,c===Pe,d,$,Q),n.$f._patchedMethods.add(this)}}},returnType:{enumerable:!0,get(){return this._p[4]}},argumentTypes:{enumerable:!0,get(){return this._p[5]}},canInvokeWith:{enumerable:!0,value(t){let e=this._p[5];return t.length!==e.length?!1:e.every((n,r)=>n.isCompatible(t[r]))}},clone:{enumerable:!0,value(t){let e=this._p.slice(0,6);return ct(...e,null,t)}},invoke:{value(t,e){let n=$.getEnv(),r=this._p,o=r[2],s=r[4],i=r[5],c=this._r,a=o===Pe,l=e.length,d=2+l;n.pushLocalFrame(d);let f=null;try{let p;a?p=t.$getHandle():(f=t.$borrowClassHandle(n),p=f.value);let u,m=t.$t;c===void 0?u=r[3]:(u=c._m.resolveTarget(t,a,n,Q),Ls&&c._c.has(an())&&(m=Ts));let h=[n.handle,p,u];for(let v=0;v!==l;v++)h.push(i[v].toJni(e[v],n));let _;m===on?_=r[6]:(_=r[7],a&&h.splice(2,0,t.$copyClassHandle(n)));let g=_.apply(null,h);return n.throwIfExceptionPending(),s.fromJni(g,n,!0)}finally{f!==null&&f.unref(n),n.popLocalFrame(NULL)}}},toString:{enumerable:!0,value(){return`function ${this.methodName}(${this.argumentTypes.map(t=>t.className).join(", ")}): ${this.returnType.className}`}}});function Ps(t,e,n,r,o,s,i=null){let c=new Set,a=uf([t,e,n,r,o,s,i,c]),l=new NativeCallback(a,r.type,["pointer","pointer"].concat(o.map(d=>d.type)));return l._c=c,l}function uf(t){return function(){return ff(arguments,t)}}function ff(t,e){let n=new b(t[0],$),[r,o,s,i,c,a,l,d]=e,f=[],p;if(s===Pe){let h=o.$C;p=new h(t[1],on,n,!1)}else p=o;let u=an();n.pushLocalFrame(3);let m=!0;$.link(u,n);try{d.add(u);let h;l===null||!lt.has(u)?h=a:h=l;let _=[],g=t.length-2;for(let C=0;C!==g;C++){let P=c[C].fromJni(t[2+C],n,!1);_.push(P),f.push(P)}let v=h.apply(p,_);if(!i.isCompatible(v))throw new Error(`Implementation for ${r} expected return value compatible with ${i.className}`);let A=i.toJni(v,n);return i.type==="pointer"&&(A=n.popLocalFrame(A),m=!1,f.push(v)),A}catch(h){let _=h.$h;return _!==void 0?n.throw(_):Script.nextTick(()=>{throw h}),i.defaultValue}finally{$.unlink(u),m&&n.popLocalFrame(NULL),d.delete(u),f.forEach(h=>{if(h===null)return;let _=h.$dispose;_!==void 0&&_.call(h)})}}function pf(t){let{holder:e,type:n}=t[0];t.some(o=>o.type===n&&o.argumentTypes.length===0)||t.push(hf([e,n]))}function hf(t){let e=mf();return Object.setPrototypeOf(e,Os),e._p=t,e}function mf(){return function(){return this}}Os=Object.create(Function.prototype,{methodName:{enumerable:!0,get(){return"valueOf"}},holder:{enumerable:!0,get(){return this._p[0]}},type:{enumerable:!0,get(){return this._p[1]}},handle:{enumerable:!0,get(){return NULL}},implementation:{enumerable:!0,get(){return null},set(t){}},returnType:{enumerable:!0,get(){let t=this.holder;return t.$f.use(t.$n)}},argumentTypes:{enumerable:!0,get(){return[]}},canInvokeWith:{enumerable:!0,value(t){return t.length===0}},clone:{enumerable:!0,value(t){throw new Error("Invalid operation")}}});function _f(t,e,n,r,o){let s=e[2]==="s"?xr:jr,i=ptr(e.substr(3)),{$f:c}=r,a,l=o.toReflectedField(n,i,s===xr?1:0);try{a=o.vaMethod("pointer",[])(o.handle,l,o.javaLangReflectField().getGenericType),o.throwIfExceptionPending()}finally{o.deleteLocalRef(l)}let d;try{d=c._getType(o.getTypeName(a))}finally{o.deleteLocalRef(a)}let f,p,u=d.type;return s===xr?(f=o.getStaticField(u),p=o.setStaticField(u)):(f=o.getField(u),p=o.setField(u)),gf([s,d,i,f,p])}function gf(t){return function(e){return new js([e].concat(t))}}function js(t){this._p=t}Object.defineProperties(js.prototype,{value:{enumerable:!0,get(){let[t,e,n,r,o]=this._p,s=$.getEnv();s.pushLocalFrame(4);let i=null;try{let c;if(e===jr){if(c=t.$getHandle(),c===null)throw new Error("Cannot access an instance field without an instance")}else i=t.$borrowClassHandle(s),c=i.value;let a=o(s.handle,c,r);return s.throwIfExceptionPending(),n.fromJni(a,s,!0)}finally{i!==null&&i.unref(s),s.popLocalFrame(NULL)}},set(t){let[e,n,r,o,,s]=this._p,i=$.getEnv();i.pushLocalFrame(4);let c=null;try{let a;if(n===jr){if(a=e.$getHandle(),a===null)throw new Error("Cannot access an instance field without an instance")}else c=e.$borrowClassHandle(i),a=c.value;if(!r.isCompatible(t))throw new Error(`Expected value compatible with ${r.className}`);let l=r.toJni(t,i);s(i.handle,a,o,l),i.throwIfExceptionPending()}finally{c!==null&&c.unref(i),i.popLocalFrame(NULL)}}},holder:{enumerable:!0,get(){return this._p[0]}},fieldType:{enumerable:!0,get(){return this._p[1]}},fieldReturnType:{enumerable:!0,get(){return this._p[2]}},toString:{enumerable:!0,value(){let t=`Java.Field{holder: ${this.holder}, fieldType: ${this.fieldType}, fieldReturnType: ${this.fieldReturnType}, value: ${this.value}}`;return t.length<200?t:`Java.Field{
	holder: ${this.holder},
	fieldType: ${this.fieldType},
	fieldReturnType: ${this.fieldReturnType},
	value: ${this.value},
}`.split(`
`).map(n=>n.length>200?n.slice(0,n.indexOf(" ")+1)+"...,":n).join(`
`)}}});var sn=class t{static fromBuffer(e,n){let r=Ns(n),o=r.getCanonicalPath().toString(),s=new File(o,"w");return s.write(e.buffer),s.close(),yf(o,n),new t(o,r,n)}constructor(e,n,r){this.path=e,this.file=n,this._factory=r}load(){let{_factory:e}=this,{codeCacheDir:n}=e,r=e.use("dalvik.system.DexClassLoader"),o=e.use("java.io.File"),s=this.file;if(s===null&&(s=e.use("java.io.File").$new(this.path)),!s.exists())throw new Error("File not found");o.$new(n).mkdirs(),e.loader=r.$new(s.getCanonicalPath(),n,null,e.loader),$.preventDetachDueToClassLoader()}getClassNames(){let{_factory:e}=this,n=e.use("dalvik.system.DexFile"),r=Ns(e),o=n.loadDex(this.path,r.getCanonicalPath(),0),s=[],i=o.entries();for(;i.hasMoreElements();)s.push(i.nextElement().toString());return s}};function Ns(t){let{cacheDir:e,tempFileNaming:n}=t,r=t.use("java.io.File"),o=r.$new(e);return o.mkdirs(),r.createTempFile(n.prefix,n.suffix+".dex",o)}function yf(t,e){e.use("java.io.File").$new(t).setWritable(!1,!1)}function bf(){switch(ue.state){case"empty":{ue.state="pending";let t=ue.factories[0],e=t.use("java.util.HashMap"),n=t.use("java.lang.Integer");ue.loaders=e.$new(),ue.Integer=n;let r=t.loader;return r!==null&&Dr(t,r),ue.state="ready",ue}case"pending":do Thread.sleep(.05);while(ue.state==="pending");return ue;case"ready":return ue}}function Dr(t,e){let{factories:n,loaders:r,Integer:o}=ue,s=o.$new(n.indexOf(t));r.put(e,s);for(let i=e.getParent();i!==null&&!r.containsKey(i);i=i.getParent())r.put(i,s)}function Rs(t){let e=lt.get(t);e===void 0&&(e=0),e++,lt.set(t,e)}function Fs(t){let e=lt.get(t);if(e===void 0)throw new Error(`Thread ${t} is not ignored`);e--,e===0?lt.delete(t):lt.set(t,e)}function vf(t){return t.slice(t.lastIndexOf(".")+1)}function Ur(t,e){let n=[],r=t.getArrayLength(e);for(let o=0;o!==r;o++){let s=t.getObjectArrayElement(e,o);try{n.push(t.getTypeName(s))}finally{t.deleteLocalRef(s)}}return n}function Ef(t){let e=t.split(".");return e[e.length-1]+".java"}var Sf=4,Ds=Process.pointerSize,Vr=class{constructor(){_e(this,"ACC_PUBLIC",1);_e(this,"ACC_PRIVATE",2);_e(this,"ACC_PROTECTED",4);_e(this,"ACC_STATIC",8);_e(this,"ACC_FINAL",16);_e(this,"ACC_SYNCHRONIZED",32);_e(this,"ACC_BRIDGE",64);_e(this,"ACC_VARARGS",128);_e(this,"ACC_NATIVE",256);_e(this,"ACC_ABSTRACT",1024);_e(this,"ACC_STRICT",2048);_e(this,"ACC_SYNTHETIC",4096);this.classFactory=null,this.ClassFactory=Ue,this.vm=null,this.api=null,this._initialized=!1,this._apiError=null,this._wakeupHandler=null,this._pollListener=null,this._pendingMainOps=[],this._pendingVmOps=[],this._cachedIsAppProcess=null;try{this._tryInitialize()}catch{}}_tryInitialize(){if(this._initialized)return!0;if(this._apiError!==null)throw this._apiError;let e;try{e=St(),this.api=e}catch(r){throw this._apiError=r,r}if(e===null)return!1;let n=new Ae(e);return this.vm=n,bs(n),Ue._initialize(n,e),this.classFactory=new Ue,this._initialized=!0,!0}_dispose(){if(this.api===null)return;let{vm:e}=this;e.perform(n=>{Ue._disposeAll(n),b.dispose(n)}),Script.nextTick(()=>{Ae.dispose(e)})}get available(){return this._tryInitialize()}get androidVersion(){return vt()}synchronized(e,n){let{$h:r=e}=e;if(!(r instanceof NativePointer))throw new Error("Java.synchronized: the first argument `obj` must be either a pointer or a Java instance");let o=this.vm.getEnv();de("VM::MonitorEnter",o.monitorEnter(r));try{n()}finally{o.monitorExit(r)}}enumerateLoadedClasses(e){this._checkAvailable();let{flavor:n}=this.api;n==="jvm"?this._enumerateLoadedClassesJvm(e):n==="art"?this._enumerateLoadedClassesArt(e):this._enumerateLoadedClassesDalvik(e)}enumerateLoadedClassesSync(){let e=[];return this.enumerateLoadedClasses({onMatch(n){e.push(n)},onComplete(){}}),e}enumerateClassLoaders(e){this._checkAvailable();let{flavor:n}=this.api;if(n==="jvm")this._enumerateClassLoadersJvm(e);else if(n==="art")this._enumerateClassLoadersArt(e);else throw new Error("Enumerating class loaders is not supported on Dalvik")}enumerateClassLoadersSync(){let e=[];return this.enumerateClassLoaders({onMatch(n){e.push(n)},onComplete(){}}),e}_enumerateLoadedClassesJvm(e){let{api:n,vm:r}=this,{jvmti:o}=n,s=r.getEnv(),i=Memory.alloc(Sf),c=Memory.alloc(Ds);o.getLoadedClasses(i,c);let a=i.readS32(),l=c.readPointer(),d=[];for(let f=0;f!==a;f++)d.push(l.add(f*Ds).readPointer());o.deallocate(l);try{for(let f of d){let p=s.getClassName(f);e.onMatch(p,f)}e.onComplete()}finally{d.forEach(f=>{s.deleteLocalRef(f)})}}_enumerateClassLoadersJvm(e){this.choose("java.lang.ClassLoader",e)}_enumerateLoadedClassesArt(e){let{vm:n,api:r}=this,o=n.getEnv(),s=r["art::JavaVMExt::AddGlobalRef"],{vm:i}=r;ve(n,o,c=>{let a=nr(l=>{let d=s(i,c,l);try{let f=o.getClassName(d);e.onMatch(f,d)}finally{o.deleteGlobalRef(d)}return!0});r["art::ClassLinker::VisitClasses"](r.artClassLinker.address,a)}),e.onComplete()}_enumerateClassLoadersArt(e){let{classFactory:n,vm:r,api:o}=this,s=r.getEnv(),i=o["art::ClassLinker::VisitClassLoaders"];if(i===void 0)throw new Error("This API is only available on Android >= 7.0");let c=n.use("java.lang.ClassLoader"),a=[],l=o["art::JavaVMExt::AddGlobalRef"],{vm:d}=o;ve(r,s,f=>{let p=rr(u=>(a.push(l(d,f,u)),!0));tr(()=>{i(o.artClassLinker.address,p)})});try{a.forEach(f=>{let p=n.cast(f,c);e.onMatch(p)})}finally{a.forEach(f=>{s.deleteGlobalRef(f)})}e.onComplete()}_enumerateLoadedClassesDalvik(e){let{api:n}=this,r=ptr("0xcbcacccd"),o=172,s=8,c=n.gDvm.add(o).readPointer(),a=c.readS32(),d=c.add(12).readPointer(),f=a*s;for(let p=0;p<f;p+=s){let m=d.add(p).add(4).readPointer();if(m.isNull()||m.equals(r))continue;let _=m.add(24).readPointer().readUtf8String();if(_.startsWith("L")){let g=_.substring(1,_.length-1).replace(/\//g,".");e.onMatch(g)}}e.onComplete()}enumerateMethods(e){let{classFactory:n}=this,r=this.vm.getEnv(),o=n.use("java.lang.ClassLoader");return He.enumerateMethods(e,this.api,r).map(s=>{let i=s.loader;return s.loader=i!==null?n.wrap(i,o,r):null,s})}scheduleOnMainThread(e){this.performNow(()=>{this._pendingMainOps.push(e);let{_wakeupHandler:n}=this;if(n===null){let{classFactory:r}=this,o=r.use("android.os.Handler"),s=r.use("android.os.Looper");n=o.$new(s.getMainLooper()),this._wakeupHandler=n}this._pollListener===null&&(this._pollListener=Interceptor.attach(Process.getModuleByName("libc.so").getExportByName("epoll_wait"),this._makePollHook()),Interceptor.flush()),n.sendEmptyMessage(1)})}_makePollHook(){let e=Process.id,{_pendingMainOps:n}=this;return function(){if(this.threadId!==e)return;let r;for(;(r=n.shift())!==void 0;)try{r()}catch(o){Script.nextTick(()=>{throw o})}}}perform(e){if(this._checkAvailable(),!this._isAppProcess()||this.classFactory.loader!==null)try{this.vm.perform(e)}catch(n){Script.nextTick(()=>{throw n})}else this._pendingVmOps.push(e),this._pendingVmOps.length===1&&this._performPendingVmOpsWhenReady()}performNow(e){return this._checkAvailable(),this.vm.perform(()=>{let{classFactory:n}=this;if(this._isAppProcess()&&n.loader===null){let o=n.use("android.app.ActivityThread").currentApplication();o!==null&&Us(n,o)}return e()})}_performPendingVmOpsWhenReady(){this.vm.perform(()=>{let{classFactory:e}=this,n=e.use("android.app.ActivityThread"),r=n.currentApplication();if(r!==null){Us(e,r),this._performPendingVmOps();return}let o=this,s=!1,i="early",c=n.handleBindApplication;c.implementation=function(d){if(d.instrumentationName.value!==null){i="late";let p=e.use("android.app.LoadedApk").makeApplication;p.implementation=function(u,m){return s||(s=!0,Bs(e,this),o._performPendingVmOps()),p.apply(this,arguments)}}c.apply(this,arguments)};let l=n.getPackageInfo.overloads.map(d=>[d.argumentTypes.length,d]).sort(([d],[f])=>f-d).map(([d,f])=>f)[0];l.implementation=function(...d){let f=l.call(this,...d);return!s&&i==="early"&&(s=!0,Bs(e,f),o._performPendingVmOps()),f}})}_performPendingVmOps(){let{vm:e,_pendingVmOps:n}=this,r;for(;(r=n.shift())!==void 0;)try{e.perform(r)}catch(o){Script.nextTick(()=>{throw o})}}use(e,n){return this.classFactory.use(e,n)}openClassFile(e){return this.classFactory.openClassFile(e)}choose(e,n){this.classFactory.choose(e,n)}retain(e){return this.classFactory.retain(e)}cast(e,n){return this.classFactory.cast(e,n)}array(e,n){return this.classFactory.array(e,n)}backtrace(e){return or(this.vm,e)}isMainThread(){let e=this.classFactory.use("android.os.Looper"),n=e.getMainLooper(),r=e.myLooper();return r===null?!1:n.$isSameObject(r)}registerClass(e){return this.classFactory.registerClass(e)}deoptimizeEverything(){let{vm:e}=this;return cr(e,e.getEnv())}deoptimizeBootImage(){let{vm:e}=this;return lr(e,e.getEnv())}deoptimizeMethod(e){let{vm:n}=this;return ar(n,n.getEnv(),e)}_checkAvailable(){if(!this.available)throw new Error("Java API not available")}_isAppProcess(){let e=this._cachedIsAppProcess;if(e===null){if(this.api.flavor==="jvm")return e=!1,this._cachedIsAppProcess=e,e;let n=new NativeFunction(Module.getGlobalExportByName("readlink"),"pointer",["pointer","pointer","pointer"],{exceptions:"propagate"}),r=Memory.allocUtf8String("/proc/self/exe"),o=1024,s=Memory.alloc(o),i=n(r,s,ptr(o)).toInt32();if(i!==-1){let c=s.readUtf8String(i);e=/^\/system\/bin\/app_process/.test(c)}else e=!0;this._cachedIsAppProcess=e}return e}};function Us(t,e){let n=t.use("android.os.Process");t.loader=e.getClassLoader(),n.myUid()===n.SYSTEM_UID.value?(t.cacheDir="/data/system",t.codeCacheDir="/data/dalvik-cache"):"getCodeCacheDir"in e?(t.cacheDir=e.getCacheDir().getCanonicalPath(),t.codeCacheDir=e.getCodeCacheDir().getCanonicalPath()):(t.cacheDir=e.getFilesDir().getCanonicalPath(),t.codeCacheDir=e.getCacheDir().getCanonicalPath())}function Bs(t,e){let n=t.use("java.io.File");t.loader=e.getClassLoader();let r=n.$new(e.getDataDir()).getCanonicalPath();t.cacheDir=r,t.codeCacheDir=r+"/cache"}var Jr=new Vr;Script.bindWeak(Jr,()=>{Jr._dispose()});var zs=Jr;globalThis.Java=zs;Ks();})();
/*! Bundled license information:

ieee754/index.js:
  (*! ieee754. BSD-3-Clause License. Feross Aboukhadijeh <https://feross.org/opensource> *)

buffer/index.js:
  (*!
   * The buffer module from node.js, for the browser.
   *
   * @author   Feross Aboukhadijeh <https://feross.org>
   * @license  MIT
   *)
*/
