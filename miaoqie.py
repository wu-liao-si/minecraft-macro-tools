import os
import sys
import time
import threading
import queue
import ctypes
from ctypes import wintypes
import tkinter as tk
import tkinter.font as tkfont

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
shell32 = ctypes.windll.shell32
winmm = ctypes.windll.winmm

MAGIC = 0x5A5A5A5A

WH_KEYBOARD_LL = 13
WH_MOUSE_LL = 14
WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
WM_SYSKEYDOWN = 0x0104
WM_SYSKEYUP = 0x0105
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_RBUTTONDOWN = 0x0204
WM_RBUTTONUP = 0x0205
WM_MBUTTONDOWN = 0x0207
WM_MBUTTONUP = 0x0208
WM_QUIT = 0x0012

LLKHF_INJECTED = 0x00000010
LLMHF_INJECTED = 0x00000001

ME_LEFTDOWN = 0x0002
ME_LEFTUP = 0x0004
ME_RIGHTDOWN = 0x0008
ME_RIGHTUP = 0x0010
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_SCANCODE = 0x0008

VK_R = 0x52
VK_8 = 0x38
VK_9 = 0x39
VK_2 = 0x32
VK_MENU = 0x12
VK_LMENU = 0xA4
VK_RMENU = 0xA5

TOGGLE_DEBOUNCE = 0.2
LEFT_DEBOUNCE = 0.05
ALT_LOCK = 2.5
KEY_HOLD = 0.025
SWITCH_DELAY = 0.025
R_LEFT_GAP = 0.025
CLICK_INTERVAL = 2.0 / 43.0
SPIN_WINDOW = 0.0015

INPUT_MOUSE = 0
INPUT_KEYBOARD = 1


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class MSG(ctypes.Structure):
    _fields_ = [("hwnd", ctypes.c_void_p), ("message", ctypes.c_uint),
                ("wParam", ctypes.c_void_p), ("lParam", ctypes.c_void_p),
                ("time", ctypes.c_uint), ("pt", POINT)]


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [("vkCode", ctypes.c_uint), ("scanCode", ctypes.c_uint),
                ("flags", ctypes.c_uint), ("time", ctypes.c_uint),
                ("dwExtraInfo", ctypes.c_void_p)]


class MSLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [("pt", POINT), ("mouseData", ctypes.c_uint),
                ("flags", ctypes.c_uint), ("time", ctypes.c_uint),
                ("dwExtraInfo", ctypes.c_void_p)]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", ctypes.c_long), ("dy", ctypes.c_long),
                ("mouseData", ctypes.c_uint), ("dwFlags", ctypes.c_uint),
                ("time", ctypes.c_uint), ("dwExtraInfo", ctypes.c_void_p)]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", ctypes.c_ushort), ("wScan", ctypes.c_ushort),
                ("dwFlags", ctypes.c_uint), ("time", ctypes.c_uint),
                ("dwExtraInfo", ctypes.c_void_p)]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [("uMsg", ctypes.c_uint), ("wParamL", ctypes.c_ushort),
                ("wParamH", ctypes.c_ushort)]


class INPUTUNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint), ("u", INPUTUNION)]


HOOKPROC = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)

user32.SetWindowsHookExW.restype = ctypes.c_void_p
user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, ctypes.c_void_p, ctypes.c_uint]
user32.UnhookWindowsHookEx.restype = ctypes.c_bool
user32.UnhookWindowsHookEx.argtypes = [ctypes.c_void_p]
user32.CallNextHookEx.restype = ctypes.c_void_p
user32.CallNextHookEx.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]
user32.GetMessageW.restype = ctypes.c_int
user32.GetMessageW.argtypes = [ctypes.POINTER(MSG), ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint]
user32.TranslateMessage.argtypes = [ctypes.POINTER(MSG)]
user32.DispatchMessageW.argtypes = [ctypes.POINTER(MSG)]
kernel32.GetCurrentThreadId.restype = ctypes.c_uint
user32.PostThreadMessageW.restype = ctypes.c_bool
user32.PostThreadMessageW.argtypes = [ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p]
kernel32.GetModuleHandleW.restype = ctypes.c_void_p
kernel32.GetModuleHandleW.argtypes = [ctypes.c_wchar_p]
user32.SendInput.restype = ctypes.c_uint
user32.SendInput.argtypes = [ctypes.c_uint, ctypes.c_void_p, ctypes.c_int]
user32.MapVirtualKeyW.restype = ctypes.c_uint
user32.MapVirtualKeyW.argtypes = [ctypes.c_uint, ctypes.c_uint]
user32.GetForegroundWindow.restype = ctypes.c_void_p
user32.GetWindowThreadProcessId.restype = ctypes.c_uint
user32.GetWindowThreadProcessId.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint)]
kernel32.OpenProcess.restype = ctypes.c_void_p
kernel32.OpenProcess.argtypes = [ctypes.c_uint, ctypes.c_bool, ctypes.c_uint]
kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
kernel32.QueryFullProcessImageNameW.restype = ctypes.c_bool
kernel32.QueryFullProcessImageNameW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_uint)]
kernel32.GetStdHandle.restype = ctypes.c_void_p
kernel32.GetStdHandle.argtypes = [ctypes.c_uint]
kernel32.GetConsoleMode.restype = ctypes.c_bool
kernel32.GetConsoleMode.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint)]
kernel32.SetConsoleMode.restype = ctypes.c_bool
kernel32.SetConsoleMode.argtypes = [ctypes.c_void_p, ctypes.c_uint]
winmm.timeBeginPeriod.argtypes = [ctypes.c_uint]
shell32.IsUserAnAdmin.restype = ctypes.c_bool
shell32.ShellExecuteW.restype = ctypes.c_void_p
shell32.ShellExecuteW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_wchar_p,
                                  ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_int]

INPUT_SIZE = ctypes.sizeof(INPUT)

_log_q = queue.Queue()
_notice_q = queue.Queue()

last_kb_tick = time.monotonic()
last_ms_tick = time.monotonic()
_kb_tid = 0
_ms_tid = 0
_watchdog_kicked = 0
_last_reinstall = time.monotonic()

left_macro_enabled = False
right_macro_enabled = False
right_phys_down = False
running_macro = False
r_was_pressed = False
alt_held = False
alt_press_at = 0.0
last_toggle_at = 0.0
last_left_at = 0.0
macro_lock = threading.Lock()
toggle_lock = threading.Lock()


def log_push(s):
    _log_q.put(s)


def _log_run():
    while True:
        drained = False
        try:
            while True:
                s = _log_q.get_nowait()
                drained = True
                try:
                    print(s, flush=True)
                except Exception:
                    pass
        except queue.Empty:
            pass
        if not drained:
            time.sleep(0.05)


def ui_notify(title, body, tone, hold):
    _notice_q.put((title, body, tone, hold))


def is_admin():
    try:
        return shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def ensure_admin():
    if is_admin():
        return True
    script = os.path.abspath(sys.argv[0])
    params = '"' + script + '"'
    for a in sys.argv[1:]:
        params += ' "' + a + '"'
    try:
        shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
    except Exception:
        pass
    return False


def disable_quick_edit():
    try:
        h = kernel32.GetStdHandle(0xFFFFFFF6)
        if not h or h == (ctypes.c_void_p(-1).value):
            return False
        mode = ctypes.c_uint()
        if not kernel32.GetConsoleMode(h, ctypes.byref(mode)):
            return False
        return kernel32.SetConsoleMode(h, (mode.value & ~0x0040) | 0x0080)
    except Exception:
        return False


def diag_foreground():
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return "(无前台窗口)"
    pid = ctypes.c_uint()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if pid.value == 0:
        return "(pid=0)"
    h = kernel32.OpenProcess(0x1000, False, pid.value)
    if not h:
        return "(打不开 pid=" + str(pid.value) + ")"
    try:
        buf = ctypes.create_unicode_buffer(1024)
        size = ctypes.c_uint(1024)
        if kernel32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(size)):
            p = buf.value
            i = p.rfind("\\")
            return p[i + 1:] if i >= 0 else p
        return "(读路径失败 pid=" + str(pid.value) + ")"
    finally:
        kernel32.CloseHandle(h)


def diag_is_minecraft(name):
    if not name:
        return False
    n = name.lower()
    return n == "javaw.exe" or n == "java.exe" or "minecraft" in n


def inject_mouse(flags, hold=0.0):
    inp = INPUT()
    inp.type = INPUT_MOUSE
    inp.u.mi.dx = 0
    inp.u.mi.dy = 0
    inp.u.mi.mouseData = 0
    inp.u.mi.dwFlags = flags
    inp.u.mi.time = 0
    inp.u.mi.dwExtraInfo = ctypes.c_void_p(MAGIC)
    sent = user32.SendInput(1, ctypes.byref(inp), INPUT_SIZE)
    if sent == 0:
        err = kernel32.GetLastError()
        log_push("[注入失败] SendInput=0 err=" + str(err) + " (err5=UIPI拦截:目标权限更高)")
    if hold > 0:
        time.sleep(hold)


def inject_key(vk, hold=0.0):
    scan = user32.MapVirtualKeyW(vk, 0)
    down = INPUT()
    down.type = INPUT_KEYBOARD
    down.u.ki.wVk = 0
    down.u.ki.wScan = scan & 0xFFFF
    down.u.ki.dwFlags = KEYEVENTF_SCANCODE
    down.u.ki.time = 0
    down.u.ki.dwExtraInfo = ctypes.c_void_p(MAGIC)
    sent = user32.SendInput(1, ctypes.byref(down), INPUT_SIZE)
    if sent == 0:
        log_push("[注入失败] SendInput=0 err=" + str(kernel32.GetLastError()))
        return
    if hold > 0:
        time.sleep(hold)
    up = INPUT()
    up.type = INPUT_KEYBOARD
    up.u.ki.wVk = 0
    up.u.ki.wScan = scan & 0xFFFF
    up.u.ki.dwFlags = KEYEVENTF_SCANCODE | KEYEVENTF_KEYUP
    up.u.ki.time = 0
    up.u.ki.dwExtraInfo = ctypes.c_void_p(MAGIC)
    for _ in range(3):
        if user32.SendInput(1, ctypes.byref(up), INPUT_SIZE) != 0:
            return
        time.sleep(0.005)
    log_push("[注入失败] key up 重试耗尽 vk=" + str(vk))


def now():
    return time.perf_counter()


def action_r_macro():
    global running_macro
    if not macro_lock.acquire(blocking=False):
        return
    running_macro = True
    try:
        inject_mouse(ME_LEFTDOWN, 0)
        inject_mouse(ME_LEFTUP, 0)
        time.sleep(R_LEFT_GAP)
        inject_key(VK_8, KEY_HOLD)
        inject_key(VK_2, KEY_HOLD)
    finally:
        running_macro = False
        macro_lock.release()


def action_left_macro():
    global running_macro
    if not macro_lock.acquire(blocking=False):
        return
    running_macro = True
    try:
        inject_key(VK_9, KEY_HOLD)
        time.sleep(SWITCH_DELAY)
        inject_key(VK_2, KEY_HOLD)
    finally:
        running_macro = False
        macro_lock.release()


def action_toggle_switch():
    global left_macro_enabled
    left_macro_enabled = not left_macro_enabled
    on = left_macro_enabled
    log_push("[开关] 秒切:已" + ("开启" if on else "关闭") + "  前台:" + diag_foreground())
    ui_notify("秒切", "已开启" if on else "已关闭", "on" if on else "off", 1200)


def action_toggle_right():
    global right_macro_enabled, right_phys_down
    right_macro_enabled = not right_macro_enabled
    right_phys_down = False
    on = right_macro_enabled
    log_push("[状态] 右键连点: " + ("ON" if on else "OFF") + "  前台:" + diag_foreground())
    ui_notify("右键连点", "已开启" if on else "已关闭", "on" if on else "off", 1200)


def handle_key(vk, msg):
    global r_was_pressed, alt_held, alt_press_at
    if vk == VK_R:
        if msg == WM_KEYDOWN or msg == WM_SYSKEYDOWN:
            if not r_was_pressed:
                r_was_pressed = True
                threading.Thread(target=action_r_macro, daemon=True).start()
        elif msg == WM_KEYUP or msg == WM_SYSKEYUP:
            r_was_pressed = False
        return
    if vk == VK_MENU or vk == VK_LMENU or vk == VK_RMENU:
        if msg == WM_KEYUP or msg == WM_SYSKEYUP:
            alt_held = False
        elif msg == WM_KEYDOWN or msg == WM_SYSKEYDOWN:
            t = now()
            if not alt_held or t - alt_press_at >= ALT_LOCK:
                alt_held = True
                alt_press_at = t
                action_toggle_right()


def handle_mouse(msg):
    global right_phys_down, last_toggle_at, last_left_at
    if msg == WM_RBUTTONDOWN:
        right_phys_down = True
    elif msg == WM_RBUTTONUP:
        right_phys_down = False
    elif msg == WM_MBUTTONDOWN:
        t = now()
        with toggle_lock:
            if t - last_toggle_at < TOGGLE_DEBOUNCE:
                return
            last_toggle_at = t
        action_toggle_switch()
    elif msg == WM_LBUTTONDOWN:
        if not left_macro_enabled or running_macro:
            return
        t = now()
        with toggle_lock:
            if t - last_left_at < LEFT_DEBOUNCE:
                return
            last_left_at = t
        threading.Thread(target=action_left_macro, daemon=True).start()


_kb_proc_ref = None
_ms_proc_ref = None
_kb_hook = None
_ms_hook = None


def _kb_proc(nCode, wParam, lParam):
    global last_kb_tick
    last_kb_tick = time.monotonic()
    try:
        if nCode >= 0:
            kb = ctypes.cast(lParam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
            if (kb.flags & LLKHF_INJECTED) == 0:
                handle_key(kb.vkCode, int(wParam or 0))
    except Exception:
        pass
    return user32.CallNextHookEx(None, nCode, wParam, lParam)


def _ms_proc(nCode, wParam, lParam):
    global last_ms_tick
    last_ms_tick = time.monotonic()
    try:
        if nCode >= 0:
            ms = ctypes.cast(lParam, ctypes.POINTER(MSLLHOOKSTRUCT)).contents
            injected = (ms.flags & LLMHF_INJECTED) != 0 or (ms.dwExtraInfo is not None and ms.dwExtraInfo == MAGIC)
            if not injected:
                handle_mouse(int(wParam or 0))
    except Exception:
        pass
    return user32.CallNextHookEx(None, nCode, wParam, lParam)


def reset_physical_state():
    global right_phys_down, r_was_pressed, alt_held
    right_phys_down = False
    r_was_pressed = False
    alt_held = False


def reinstall_all():
    global _watchdog_kicked
    _watchdog_kicked = 1
    reset_physical_state()
    if _kb_tid:
        user32.PostThreadMessageW(_kb_tid, WM_QUIT, None, None)
    if _ms_tid:
        user32.PostThreadMessageW(_ms_tid, WM_QUIT, None, None)


def hooks_run(kind):
    global _kb_tid, _ms_tid, _kb_proc_ref, _ms_proc_ref, _kb_hook, _ms_hook, _watchdog_kicked, last_kb_tick, last_ms_tick
    tid = kernel32.GetCurrentThreadId()
    if kind == "kb":
        _kb_tid = tid
    else:
        _ms_tid = tid
    mod = kernel32.GetModuleHandleW(None)
    hook_id = WH_KEYBOARD_LL if kind == "kb" else WH_MOUSE_LL
    name = "键盘" if kind == "kb" else "鼠标"
    while True:
        if kind == "kb":
            proc = HOOKPROC(_kb_proc)
            _kb_proc_ref = proc
        else:
            proc = HOOKPROC(_ms_proc)
            _ms_proc_ref = proc
        h = user32.SetWindowsHookExW(hook_id, proc, mod, 0)
        if not h:
            log_push("[错误] " + name + "钩子安装失败 err=" + str(kernel32.GetLastError()) + "，2 秒后重试")
            time.sleep(2)
            continue
        if kind == "kb":
            _kb_hook = h
            last_kb_tick = time.monotonic()
        else:
            _ms_hook = h
            last_ms_tick = time.monotonic()
        log_push("[就绪] " + name + "钩子已安装，全局生效")
        msg = MSG()
        r = user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
        if r > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        user32.UnhookWindowsHookEx(h)
        if _watchdog_kicked:
            _watchdog_kicked = 0
            log_push("[看门狗] " + name + "钩子已自动重装")
        else:
            log_push("[警告] " + name + "钩子消息循环退出，1 秒后重装" if r != -1 else "[警告] " + name + "钩子消息循环异常，重装钩子")
        time.sleep(1)


def clicker_run():
    global right_macro_enabled, right_phys_down
    nxt = 0.0
    while True:
        if not (right_macro_enabled and right_phys_down):
            nxt = 0.0
            time.sleep(0.002)
            continue
        t = now()
        if nxt <= 0.0:
            nxt = t
        if t >= nxt:
            inject_mouse(ME_RIGHTDOWN, 0)
            inject_mouse(ME_RIGHTUP, 0)
            nxt += CLICK_INTERVAL
            if nxt <= t:
                nxt = t + CLICK_INTERVAL
        remain = nxt - now()
        if remain > SPIN_WINDOW:
            time.sleep(remain - SPIN_WINDOW)
        elif remain > 0:
            while now() < nxt:
                if not (right_macro_enabled and right_phys_down):
                    break


def watchdog_run():
    global _last_reinstall, left_macro_enabled, right_macro_enabled
    tick_s = 4.0
    ms_stale = 15.0
    kb_stale = 30.0
    grace = 20.0
    backstop = 300.0
    ms_bad = 0
    kb_bad = 0
    while True:
        time.sleep(tick_s)
        try:
            t = time.monotonic()
            since = t - _last_reinstall
            enabled = left_macro_enabled or right_macro_enabled
            if enabled and (t - last_ms_tick) > ms_stale:
                ms_bad += 1
            else:
                ms_bad = 0
            if enabled and (t - last_kb_tick) > kb_stale:
                kb_bad += 1
            else:
                kb_bad = 0
            confirmed = ms_bad >= 2 or kb_bad >= 2
            if (confirmed and since > grace) or since > backstop:
                ms_bad = 0
                kb_bad = 0
                _last_reinstall = t
                reinstall_all()
        except Exception:
            pass


class Island:
    def __init__(self, root):
        self.root = root
        self.top = tk.Toplevel(root)
        self.top.overrideredirect(True)
        self.top.attributes("-topmost", True)
        self.top.attributes("-transparentcolor", "#010101")
        self.top.configure(bg="#010101")
        self.top.withdraw()
        self.canvas = tk.Canvas(self.top, bg="#010101", highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.title = ""
        self.body = ""
        self.tone = "info"
        self.hold = 1200
        self.phase = "hide"
        self.t0 = 0.0
        self.alpha = 0.0
        self.ftitle = tkfont.Font(family="Microsoft YaHei UI", size=10, weight="bold")
        self.fbody = tkfont.Font(family="Microsoft YaHei UI", size=10)

    def tick(self):
        try:
            while True:
                n = _notice_q.get_nowait()
                self.title, self.body, self.tone, self.hold = n
                self.phase = "in"
                self.t0 = time.perf_counter()
        except queue.Empty:
            pass
        cur = time.perf_counter()
        dt = (cur - self.t0) * 1000.0
        if self.phase == "in":
            self.alpha = min(1.0, dt / 130.0)
            if self.alpha >= 1.0:
                self.phase = "show"
                self.t0 = cur
        elif self.phase == "show":
            self.alpha = 1.0
            if dt >= self.hold:
                self.phase = "out"
                self.t0 = cur
        elif self.phase == "out":
            self.alpha = max(0.0, 1.0 - dt / 170.0)
            if self.alpha <= 0.0:
                self.phase = "hide"
                self.top.withdraw()
        if self.phase != "hide":
            self.draw()
        self.root.after(16, self.tick)

    def draw(self):
        tw = self.ftitle.measure(self.title) if self.title else 0
        bw = self.fbody.measure(self.body) if self.body else 0
        pad_l = 14
        dot = 8
        gap = 8
        sep = 10
        pad_r = 16
        W = pad_l + dot + gap + tw + (sep + bw if bw else 0) + pad_r
        H = 32
        W = max(W, 150)
        sw = self.root.winfo_screenwidth()
        x = (sw - W) // 2
        y = 110
        self.top.geometry(str(W) + "x" + str(H) + "+" + str(x) + "+" + str(y))
        self.top.attributes("-alpha", self.alpha)
        self.top.deiconify()
        self.canvas.delete("all")
        self.canvas.configure(width=W, height=H)
        col = "#23232B"
        self.canvas.create_rectangle(H / 2, 0, W - H / 2, H, fill=col, outline=col)
        self.canvas.create_oval(0, 0, H, H, fill=col, outline=col)
        self.canvas.create_oval(W - H, 0, W, H, fill=col, outline=col)
        tone = {"info": "#7CBBA6", "on": "#7BD389", "off": "#E09E9E"}.get(self.tone, "#7CBBA6")
        cy = H / 2
        self.canvas.create_oval(pad_l, cy - dot / 2, pad_l + dot, cy + dot / 2, fill=tone, outline=tone)
        tx = pad_l + dot + gap
        self.canvas.create_text(tx, cy, anchor="w", text=self.title, fill="#F2F2F2", font=self.ftitle)
        if bw:
            bx = tx + tw + sep
            self.canvas.create_text(bx, cy, anchor="w", text=self.body, fill="#C8CCD2", font=self.fbody)


def banner(quick_off, admin_flag):
    print("========================================")
    print(" 秒切")
    print("----------------------------------------")
    print(" 中键  秒切开关              [关]")
    print(" ALT   右键连点 21.5        [关]")
    print(" R     左键→8→2             始终启用")
    print(" 左键  9→2                  秒切开时")
    print("----------------------------------------")
    print(" 管理员:" + ("是" if admin_flag else "否") + "  QuickEdit:" + ("关" if quick_off else "开") + "  Ctrl+C退出")
    print("========================================", flush=True)


def main():
    try:
        winmm.timeBeginPeriod(1)
    except Exception:
        pass
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if os.environ.get("CLICKER_SKIP_ADMIN") != "1":
        if not ensure_admin():
            return
    quick_off = disable_quick_edit()
    admin_flag = is_admin()
    root = tk.Tk()
    root.withdraw()
    island = Island(root)
    threading.Thread(target=_log_run, daemon=True).start()
    banner(quick_off, admin_flag)
    fg = diag_foreground()
    log_push("[诊断] 管理员:" + ("是" if admin_flag else "否") + "  前台窗口:" + fg)
    if diag_is_minecraft(fg):
        log_push("[提示] 检测到 Minecraft:若点击无效,请在 游戏设置→鼠标 关闭 Raw Input(原始输入)")
    ui_notify("秒切", "已启动 · 中键 / ALT 开关", "info", 1600)
    threading.Thread(target=lambda: hooks_run("kb"), daemon=True).start()
    threading.Thread(target=lambda: hooks_run("ms"), daemon=True).start()
    threading.Thread(target=clicker_run, daemon=True).start()
    threading.Thread(target=watchdog_run, daemon=True).start()
    root.after(50, island.tick)
    root.mainloop()


if __name__ == "__main__":
    main()
