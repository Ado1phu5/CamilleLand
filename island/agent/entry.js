import JavaBridge from 'frida-java-bridge';
globalThis.Java = JavaBridge;
require('./agent.js');
