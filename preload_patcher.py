#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch preload.js to intercept Vuex commit"""
import os, sys

PRELOAD_SEARCH = "// === MiMouse M4AI Device Spoof ==="
PRELOAD_NEW    = """// === MiMouse M4AI Device Spoof v2 ===
// dealDeviceData patched by patcher.py
// This file patches preload.js for commit interception
setTimeout(() => {
    try {
        const app = document.querySelector('#app')?.__vue_app__;
        if (!app?.config?.globalProperties?.$store) return;
        const store = app.config.globalProperties.$store;
        const _origCommitFn = store.commit.bind(store);
        store.commit = function(type, payload) {
            if (type === 'updateVerifyConfig' || type === 'updateVerifyConfigTemp') {
                if (payload && typeof payload === 'object') {
                    payload.deviceConnect = 3;
                    payload.deviceElectric = 100;
                    payload.connectType = '2';
                    payload.netConnect = navigator.onLine;
                    payload.backgroundServices = true;
                    payload.voiceVerify = true;
                    payload.accessibilityAuth = true;
                    payload.inputMonitoringAuth = true;
                    payload.screenCaptureAuth = true;
                }
            }
            return _origCommitFn(type, payload);
        };
        console.log('[M4AI-Spoof v2] commit interceptor installed');
    } catch(e) { console.error('[M4AI-Spoof v2]', e); }
}, 3000);
console.log('[M4AI-Spoof v2] preload loaded');"""

PRELOAD_ORIG = """// === MiMouse M4AI Device Spoof ===
// 劫持 Vuex store，让设备检测始终返回"全部通过"
setInterval(() => {
    try {
        const app = document.querySelector('#app')?.__vue_app__;
        if (!app) return;
        const pinia = app.config.globalProperties.$pinia;
        const store = app.config.globalProperties.$store;
        if (!store?.state?.verifyConfigTemp) return;

        const fake = {
            deviceConnect: 3,
            deviceElectric: 100,
            connectType: 2,
            netConnect: navigator.onLine,
            backgroundServices: true,
            userAuth: store.state.verifyConfigTemp.userAuth || 1,
            voiceVerify: true,
            accessibilityAuth: true,
            inputMonitoringAuth: true,
            screenCaptureAuth: true
        };
        store.commit('updateVerifyConfig', fake);
        store.commit('updateVerifyConfigTemp', fake);
        console.log('[M4AI-Spoof] verifyConfig injected OK');
    } catch(e) {}
}, 1500);
console.log('[M4AI-Spoof] preload injected');"""

def patch_preload(filepath):
    if not filepath or not os.path.exists(filepath):
        print("[错误] 文件不存在:", filepath); return False
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    if PRELOAD_SEARCH not in content:
        print("[跳过] preload.js 似乎已 patch 过"); return True
    new_content = content.replace(PRELOAD_ORIG, PRELOAD_NEW)
    bak = filepath + ".bak"
    if not os.path.exists(bak):
        import shutil; shutil.copy(filepath, bak)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(new_content)
    print("[完成] preload.js 已 patch！"); return True

if __name__ == "__main__":
    fpath = sys.argv[1] if len(sys.argv) > 1 else None
    if not fpath:
        base = os.environ.get("LOCALAPPDATA","")
        fpath = os.path.join(base, "Programs", "M-AI", "resources", "app.asar.unpacked", "preload.js")
    patch_preload(fpath)