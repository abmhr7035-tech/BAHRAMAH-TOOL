import os
import platform
import shutil
import subprocess
import socket
import json
import re
import time
from datetime import datetime
from contextlib import redirect_stdout
from io import StringIO

VERSION = "2.2"

def command(cmd, timeout=10):
    try:
        return subprocess.check_output(
            cmd, shell=True, text=True,
            stderr=subprocess.DEVNULL,
            timeout=timeout
        ).strip()
    except:
        return "غير متاح"

def title():
    os.system("clear")
    print("""
╔══════════════════════════════════╗
║                                  ║
║             M H T                ║
║       MOBILE HANDY TOOLS         ║
║                                  ║
║       أدوات الهاتف الذكية        ║
║            VERSION 2.2           ║
║                                  ║
╚══════════════════════════════════╝
""")

def device_info():
    print("\n===== معلومات الجهاز =====")
    print("الشركة:", command("getprop ro.product.manufacturer"))
    print("الطراز:", command("getprop ro.product.model"))
    print("اسم الجهاز:", command("getprop ro.product.device"))
    print("إصدار Android:", command("getprop ro.build.version.release"))
    print("مستوى API:", command("getprop ro.build.version.sdk"))
    print("المعمارية:", platform.machine())
    print("Python:", platform.python_version())

    print("\n===== المعالج =====")
    print("الأنوية:", os.cpu_count())
    print("نوع المعالج:", command("getprop ro.soc.model"))
    print("الشركة:", command("getprop ro.soc.manufacturer"))

def memory_info():
    print("\n===== ذاكرة RAM =====")
    try:
        data = {}
        with open("/proc/meminfo") as f:
            for line in f:
                p = line.split()
                if len(p) >= 2:
                    data[p[0].rstrip(":")] = int(p[1])

        total = data["MemTotal"] / 1024
        available = data["MemAvailable"] / 1024

        print("الإجمالي:", round(total), "MB")
        print("المستخدم تقريباً:", round(total-available), "MB")
        print("المتاح:", round(available), "MB")
    except:
        print("تعذر قراءة الذاكرة")

def ram_monitor():
    print("\n===== مراقبة RAM =====")
    print("سيتم تسجيل 5 قراءات، بفاصل ثانيتين.\n")

    for i in range(5):
        try:
            data = {}
            with open("/proc/meminfo") as f:
                for line in f:
                    p = line.split()
                    if len(p) >= 2:
                        data[p[0].rstrip(":")] = int(p[1])

            total = data["MemTotal"] / 1024
            available = data["MemAvailable"] / 1024
            used = total - available

            print(
                f"القراءة {i+1}: "
                f"المستخدم {used:.0f} MB | "
                f"المتاح {available:.0f} MB"
            )
            if i < 4:
                time.sleep(2)
        except:
            print("تعذر قراءة الذاكرة")
            break

def show_disk(path, name):
    try:
        total, used, free = shutil.disk_usage(path)
        print("\n" + name)
        print("الإجمالي:", round(total/1024**3, 2), "GB")
        print("المستخدم:", round(used/1024**3, 2), "GB")
        print("المتاح:", round(free/1024**3, 2), "GB")
    except:
        print(name, ": غير متاحة")

def storage_info():
    print("\n===== مساحة التخزين =====")
    show_disk("/", "مساحة Termux")

    path = os.path.expanduser("~/storage/shared")
    if os.path.exists(path):
        show_disk(path, "مساحة الهاتف")

def battery_info():
    print("\n===== البطارية =====")
    result = command("termux-battery-status")

    try:
        data = json.loads(result)
        print("الشحن:", data.get("percentage"), "%")
        print("الحالة:", data.get("status"))
        print("الحرارة:", data.get("temperature"))
        print("مصدر الطاقة:", data.get("plugged", "غير متاح"))
    except:
        print("خدمة البطارية غير متاحة")

def network_info():
    print("\n===== الشبكة =====")
    print("اسم الجهاز:", socket.gethostname())

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("192.0.2.1", 80))
        print("IP المحلي:", s.getsockname()[0])
        s.close()
    except:
        print("IP المحلي غير متاح")

    print("\n===== Wi-Fi =====")
    result = command("termux-wifi-connectioninfo")

    try:
        data = json.loads(result)
        print("الشبكة:", data.get("ssid", "غير متاح"))
        print("سرعة الاتصال:", data.get("link_speed_mbps", "غير متاح"))
        print("الإشارة:", data.get("rssi", "غير متاح"))
    except:
        print("معلومات Wi-Fi غير متاحة")

def network_diagnostics():
    print("\n===== تشخيص الإنترنت =====")

    result = command("ping -c 4 -W 3 1.1.1.1", 18)

    if "bytes from" in result:
        print("الاتصال: ناجح")
        match = re.search(r"= ([\d.]+)/([\d.]+)/", result)
        if match:
            print("متوسط Ping:", match.group(2), "ms")
    else:
        print("الاتصال: فشل أو غير متاح")

    print("\n===== الوصول إلى المواقع =====")
    result = command(
        "curl -sS -o /dev/null -w '%{http_code}' "
        "--max-time 10 https://google.com"
    )
    print("HTTP:", result)

    print("\n===== IP العام =====")
    result = command(
        "curl -sS --max-time 10 https://api.ipify.org"
    )
    print(result if result else "غير متاح")

def android_details():
    print("\n===== تفاصيل Android =====")
    properties = {
        "إصدار النظام": "ro.build.version.release",
        "مستوى API": "ro.build.version.sdk",
        "رقم البناء": "ro.build.display.id",
        "النواة": "os.version",
        "العلامة التجارية": "ro.product.brand",
        "الشركة المصنعة": "ro.product.manufacturer",
        "طراز الجهاز": "ro.product.model"
    }

    for name, prop in properties.items():
        print(name + ":", command("getprop " + prop))

def large_files():
    print("\n===== تحليل الملفات الكبيرة =====")

    folder = os.path.expanduser("~/storage/shared/Download")

    if not os.path.isdir(folder):
        print("مجلد Download غير متاح")
        return

    files = []

    try:
        for root, dirs, names in os.walk(folder):
            dirs[:] = [d for d in dirs if not d.startswith(".")]

            for name in names:
                path = os.path.join(root, name)
                try:
                    size = os.path.getsize(path)
                    files.append((size, path))
                except OSError:
                    pass

        files.sort(reverse=True)

        if not files:
            print("لا توجد ملفات")
            return

        print("أكبر 10 ملفات في Download:\n")

        for size, path in files[:10]:
            print(
                f"{size / 1024**2:.2f} MB"
                f" | {os.path.basename(path)}"
            )

        print("\nهذا تحليل فقط؛ لم يتم حذف أي ملف.")

    except Exception as e:
        print("تعذر الفحص:", e)

def check_tools():
    print("\n===== فحص أدوات Termux =====")

    tools = [
        "python",
        "git",
        "curl",
        "ping",
        "ssh",
        "pkg",
        "termux-battery-status",
        "termux-wifi-connectioninfo"
    ]

    for tool in tools:
        path = shutil.which(tool)
        print(tool + ":", "متوفر" if path else "غير متوفر")

def reports_list():
    print("\n===== التقارير السابقة =====")

    folder = os.path.expanduser("~/storage/shared/Download")

    if not os.path.isdir(folder):
        print("مجلد Download غير متاح")
        return

    reports = sorted(
        [f for f in os.listdir(folder)
         if f.startswith("MHT_Report_") and f.endswith(".txt")],
        reverse=True
    )

    if not reports:
        print("لا توجد تقارير محفوظة")
        return

    for i, name in enumerate(reports[:30], 1):
        print(f"{i}. {name}")

    print("\nعدد التقارير:", len(reports))

def all_info():
    device_info()
    memory_info()
    storage_info()
    battery_info()
    network_info()
    network_diagnostics()

def save_report():
    print("\n===== حفظ التقرير =====")

    output = StringIO()

    with redirect_stdout(output):
        print("MHT - MOBILE HANDY TOOLS")
        print("VERSION:", VERSION)
        print("التاريخ:", datetime.now())
        all_info()

    folder = os.path.expanduser("~/storage/shared/Download")

    if not os.path.isdir(folder):
        print("مجلد Download غير متاح")
        return

    filename = "MHT_Report_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".txt"
    path = os.path.join(folder, filename)

    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(output.getvalue())

        print("تم حفظ التقرير بنجاح")
        print("الموقع:", path)
    except Exception as e:
        print("تعذر الحفظ:", e)

while True:
    title()

    print("1. معلومات الجهاز")
    print("2. معلومات الشبكة")
    print("3. مساحة التخزين")
    print("4. معلومات RAM")
    print("5. معلومات البطارية")
    print("6. جميع المعلومات")
    print("7. تشخيص الإنترنت")
    print("8. حفظ تقرير TXT")
    print("9. مراقبة RAM")
    print("10. التقارير السابقة")
    print("11. تحليل الملفات الكبيرة")
    print("12. فحص أدوات Termux")
    print("13. تفاصيل Android")
    print("0. خروج")

    choice = input("\nاختر رقمًا: ").strip()

    actions = {
        "1": device_info,
        "2": network_info,
        "3": storage_info,
        "4": memory_info,
        "5": battery_info,
        "6": all_info,
        "7": network_diagnostics,
        "8": save_report,
        "9": ram_monitor,
        "10": reports_list,
        "11": large_files,
        "12": check_tools,
        "13": android_details
    }

    if choice == "0":
        print("\nشكراً لاستخدام MHT")
        break

    action = actions.get(choice)

    if action:
        action()
    else:
        print("اختيار غير صحيح")

    input("\nاضغط Enter للمتابعة...")
