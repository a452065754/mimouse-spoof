#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MiMouse M4AI Device Spoof - 一键补丁器
Target: M-AI v5.0.0 (app.970b6ddd.js + preload.js)
"""
import os, re, shutil, sys

# ====== app.970b6ddd.js patch 规则 ======
# Patch 1: dealDeviceData - local verification
TARGET_POS   = 12254538
OLD_PATTERN  = r"dealDeviceData\(e\)\{let t=0,n=-1,r="";e&&e\.length>0&&e\.forEach\(e=>\{let i=e\.state;t<i&&\(t=i,r=e\.connectType,n=-1,3==t&&\(n=e\.electric\)\)\}\);let i=this\.\$store\.state\.verifyConfigTemp;i\.deviceConnect=t,i\.deviceElectric=n,i\.connectType=r,this\.\$store\.commit\("updateVerifyConfigTemp",i\),this\.removeVerityTimer\(\);let a=this;this\.verityTimer=setTimeout\(\(\)=>\{a\.verityNetwork\(\)\},200\)\}"
NEW_BODY     = 'dealDeviceData(e){let i=this.$store.state.verifyConfigTemp;i.deviceConnect=3,i.deviceElectric=100,i.connectType="2",this.$store.commit("updateVerifyConfigTemp",i),this.removeVerityTimer();let a=this;this.verityTimer=setTimeout(()=>{a.verityNetwork()},200)}'

# Patch 2: sendTerminalData - cloud verification (X-AI-VID/X-AI-UID headers)
OLD_PATTERN2 = r'ue\.on\("sendTerminalData",\(e,t\)=>\{const n=\{\};n\.productID=t\.productID,n\.localIP=\[\.\.\.t\.localIP\],n\.deviceList=\[\.\.\.t\.deviceList\],this\.\$store\.commit\("updateTerminalData",n\)\}'
NEW_BODY2    = 'ue.on("sendTerminalData",(e,t)=>{const n={};n.productID="MiMouse-M4AI";n.localIP=["192.168.1.100"];n.deviceList=["M4AI-FAKE123"];this.$store.commit("updateTerminalData",n)})'

# Patch 3: canIUseMAI - bypass device type check (sets isPassCheck=true)
OLD_PATTERN3 = r'canIUseMAI\(e=\[\],t="mai"\)\{let n=\(0,E\.ZM\)\(e,t\),r=E\.Rd\.some\(e=>n\.includes\(e\)\);this\.passStatus\(r\),this\.changeUserType\(n\)\}'
NEW_BODY3    = 'canIUseMAI(e=[],t="mai"){this.passStatus(true),this.changeUserType(["mai"])}'

# Patch 4: checkNormalUser - bypass normal user restriction
OLD_PATTERN4 = r'checkNormalUser\(\)\{return E\.xH\.includes\(this\.typeParams\.vipType\)&&""!==this\.accountInfo\.userid&&u\.Ay\.getDaysBetween\(this\.\$store\.state\.accountInfo\.createtime\)>this\.\$custom\.checkNormalUserDays\}'
NEW_BODY4    = 'checkNormalUser(){return false}'

# ====== preload.js patch 规则 ======
PRELOAD_OLD  = """// === MiMouse M4AI Device Spoof ===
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

PRELOAD_NEW  = """// === MiMouse M4AI Device Spoof v3 ===
// Patches: dealDeviceData + updateTerminalData for cloud verification
setTimeout(() => {
    try {
        const app = document.querySelector('#app')?.__vue_app__;
        if (!app?.config?.globalProperties?.$store) return;
        const store = app.config.globalProperties.$store;
        const _origCommitFn = store.commit.bind(store);
        
        // Fake M4AI device data for cloud verification
        const FAKE_DEVICE = {
            productID: "MiMouse-M4AI",
            deviceList: ["M4AI-" + Math.random().toString(36).substring(2, 10).toUpperCase()],
            localIP: ["192.168.1." + Math.floor(Math.random()*255)]
        };
        
        store.commit = function(type, payload) {
            // Patch 1: Local verification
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
            // Patch 2: Cloud verification - inject fake device data
            if (type === 'updateTerminalData' && payload) {
                payload.productID = FAKE_DEVICE.productID;
                payload.deviceList = [...FAKE_DEVICE.deviceList];
                payload.localIP = [...FAKE_DEVICE.localIP];
                console.log('[M4AI-Spoof v3] TerminalData injected:', payload.productID);
            }
            return _origCommitFn(type, payload);
        };
        console.log('[M4AI-Spoof v3] commit interceptor installed');
    } catch(e) { console.error('[M4AI-Spoof v3]', e); }
}, 3000);
console.log('[M4AI-Spoof v3] preload loaded');"""

def find_mai_path():
    local = os.path.join(os.environ.get("LOCALAPPDATA",""), "Programs", "M-AI",
                          "resources", "app.asar.unpacked", "js", "app.970b6ddd.js")
    if os.path.exists(local): return os.path.dirname(os.path.dirname(local))
    for drive in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        if os.path.exists(f"{drive}:\\"):
            for root, dirs, files in os.walk(f"{drive}:\\"):
                if "app.970b6ddd.js" in files and "M-AI" in root:
                    up = os.path.dirname(os.path.dirname(root))
                    if os.path.exists(os.path.join(up, "preload.js")):
                        return up
    return None

def patch_js(filepath):
    if not filepath or not os.path.exists(filepath):
        print("  [错误] 文件不存在:", filepath); return False
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    
    patched = False
    
    # Patch 1: dealDeviceData (local verification)
    if "deviceConnect=3" not in content:
        match = re.search(OLD_PATTERN, content)
        if match:
            print(f"  [定位] dealDeviceData @ 字符位置 {match.start()}")
            content = content[:match.start()] + NEW_BODY + content[match.end():]
            patched = True
            print("  [完成] dealDeviceData 已 patch")
        else:
            print("  [警告] 未找到 dealDeviceData，可能版本不匹配")
    else:
        print("  [跳过] dealDeviceData 已 patch 过")
    
    # Patch 2: sendTerminalData (cloud verification)
    if 'productID="MiMouse-M4AI"' not in content:
        match2 = re.search(OLD_PATTERN2, content)
        if match2:
            print(f"  [定位] sendTerminalData @ 字符位置 {match2.start()}")
            content = content[:match2.start()] + NEW_BODY2 + content[match2.end():]
            patched = True
            print("  [完成] sendTerminalData 已 patch")
        else:
            print("  [警告] 未找到 sendTerminalData")
    else:
        print("  [跳过] sendTerminalData 已 patch 过")
    
    # Patch 3: canIUseMAI - bypass device type check
    if 'passStatus(true)' not in content:
        match3 = re.search(OLD_PATTERN3, content)
        if match3:
            print(f"  [定位] canIUseMAI @ 字符位置 {match3.start()}")
            content = content[:match3.start()] + NEW_BODY3 + content[match3.end():]
            patched = True
            print("  [完成] canIUseMAI 已 patch")
        else:
            print("  [警告] 未找到 canIUseMAI")
    else:
        print("  [跳过] canIUseMAI 已 patch 过")
    
    # Patch 4: checkNormalUser - bypass normal user restriction
    if 'checkNormalUser(){return false}' not in content:
        match4 = re.search(OLD_PATTERN4, content)
        if match4:
            print(f"  [定位] checkNormalUser @ 字符位置 {match4.start()}")
            content = content[:match4.start()] + NEW_BODY4 + content[match4.end():]
            patched = True
            print("  [完成] checkNormalUser 已 patch")
        else:
            print("  [警告] 未找到 checkNormalUser")
    else:
        print("  [跳过] checkNormalUser 已 patch 过")
    
    if not patched:
        print("  [跳过] app.970b6ddd.js 无需修改")
        return True
    
    bak = filepath + ".bak"
    if not os.path.exists(bak): shutil.copy(filepath, bak); print(f"  [备份] → {bak}")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  [完成] app.970b6ddd.js 保存成功")
    return True

def patch_preload(filepath):
    if not filepath or not os.path.exists(filepath):
        print("  [跳过] preload.js 不存在，跳过"); return True
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    if "M4AI-Spoof v2" in content:
        print("  [跳过] preload.js 似乎已 patch 过了"); return True
    if PRELOAD_OLD not in content:
        print("  [跳过] 未找到旧版 preload 代码，跳过"); return True
    bak = filepath + ".bak"
    if not os.path.exists(bak): shutil.copy(filepath, bak); print(f"  [备份] → {bak}")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content.replace(PRELOAD_OLD, PRELOAD_NEW))
    print(f"  [完成] preload.js 已 patch！"); return True

def main():
    print("=" * 45)
    print("  MiMouse M4AI 设备伪装补丁器 v4")
    print("=" * 45)
    base = None
    if len(sys.argv) > 1:
        base = sys.argv[1]
        print(f"[参数] 使用指定路径: {base}")
    else:
        print("[搜索] 自动查找 M-AI 安装位置...")
        base = find_mai_path()
        if base: print(f"[发现] {base}")
    if not base:
        print("[错误] 未找到 M-AI 安装目录！")
        print("提示: python patcher.py <app.asar.unpacked目录>")
        input(); sys.exit(1)
    js_file = os.path.join(base, "js", "app.970b6ddd.js")
    preload_file = os.path.join(base, "preload.js")
    print()
    ok1 = patch_js(js_file)
    ok2 = patch_preload(preload_file)
    print()
    if ok1 and ok2:
        print("✅ 全部补丁应用成功！请重启咪鼠AI软件。")
    else:
        print("❌ 部分补丁失败，请检查上方错误信息。")
    input()

if __name__ == "__main__": main()