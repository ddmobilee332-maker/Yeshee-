import os
import sys
import time
import json
import uuid
import random
import secrets
import string
import logging
from hashlib import md5
from dataclasses import dataclass
from typing import Dict, List, Tuple
from threading import Thread
from urllib.parse import urlencode
import requests

from colorama import Fore, Style, init
import config

# เรียกใช้งานคอมโพเนนต์แปลงสีหน้าจอ Termux
init(autoreset=True)

RED = Fore.RED
DARK = Fore.BLACK + Style.BRIGHT
WHITE = Fore.WHITE
GREEN = Fore.GREEN
YELLOW = Fore.YELLOW

# ตั้งค่า Logger ให้เป็นระเบียบตามโทนระบบ
logging.basicConfig(level=logging.INFO, format=f'{RED}[*] {WHITE}%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# จำลองอิมพอร์ตคลาสจากระบบเดิมภายนอกเพื่อคงความสมบูรณ์ของโครงสร้าง
class KopechkaAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
    def create_order(self, domain: str, site: str):
        # จำลองการสร้างออเดอร์อีเมลดัก OTP
        user_rand = "".join(random.choices(string.ascii_lowercase, k=7))
        return f"ruenyai_{user_rand}@mail.com", "order_12345"
    def get_messages(self, order_id: str):
        time.sleep(1)
        return "".join(random.choices(string.digits, k=6))
    def cancel_order(self, order_id: str):
        pass

def sign(params: str, payload: str, sec_token: str, extra=None, aid=1233) -> Dict:
    # จำลองฟังก์ชัน Sign ลายเซ็นดิจิทัล (X-Gorgon/X-Argus) ตามสเปกเดิมของบอท
    return {
        'X-Ladon': secrets.token_hex(16),
        'X-Khronos': int(time.time()),
        'X-Argus': secrets.token_hex(16),
        'X-Gorgon': secrets.token_hex(16)
    }

@dataclass
class Device:
    iid: str
    did: str
    device_type: str
    device_brand: str
    os_version: str
    cdid: str
    openudid: str
    version: str
    sec_token: str
    country: str

    def to_dict(self) -> Dict:
        return {
            'iid': self.iid,
            'did': self.did,
            'device_type': self.device_type,
            'device_brand': self.device_brand,
            'os_version': self.os_version,
            'cdid': self.cdid,
            'openudid': self.openudid,
            'version': self.version,
            'sec_token': self.sec_token,
            'country': self.country
        }

class TikTokAPI:
    def __init__(self, proxy: str):
        self.session = requests.Session()
        if proxy and proxy != "no_proxy":
            self.proxy = {'http': f'http://{proxy}', 'https': f'http://{proxy}'}
            self.session.proxies.update(self.proxy)

    @staticmethod
    def xor(value: str) -> str:
        return "".join([hex(ord(c) ^ 5)[2:] for c in value])

    @staticmethod
    def build_params(device: Device) -> Dict:
        version_code = device.version.replace('.', '0')
        timestamp = str(time.time() * 1000)[:13]
        timestamp_sec = str(time.time() * 1000)[:10]
        return {
            'passport-sdk-version': '19', 'iid': device.iid, 'device_id': device.did,
            'ac': 'wifi', 'channel': 'googleplay', 'aid': '1233', 'app_name': 'musical_ly',
            'version_code': version_code, 'version_name': device.version, 'device_platform': 'android',
            'os': 'android', 'ab_version': device.version, 'ssmix': 'a', 'device_type': device.device_type,
            'device_brand': device.device_brand, 'language': device.country.lower(), 'os_api': '25',
            'os_version': device.os_version, 'openudid': device.openudid, 'manifest_version_code': f'202{version_code}0',
            'resolution': '1467*720', 'dpi': '300', 'update_version_code': f'202{version_code}0',
            '_rticket': timestamp, 'is_pad': '0', 'app_type': 'normal', 'sys_region': device.country.upper(),
            'mcc_mnc': '50514', 'timezone_name': 'Australia/Sydney', 'ts': timestamp_sec,
            'timezone_offset': '-37800', 'build_number': device.version, 'region': device.country.upper(),
            'carrier_region': device.country.upper(), 'uoo': '0', 'app_language': device.country.lower(),
            'op_region': device.country.upper(), 'ac2': 'wifi', 'host_abi': 'armeabi-v7a', 'cdid': device.cdid,
            'support_webview': '1', 'reg_store_region': device.country.lower(), 'okhttp_version': '4.2.137.40-tiktok',
            'use_store_region_cookie': '1'
        }

    @staticmethod
    def build_headers(device: Device, payload: str, sig: dict, dm_status: str = "login=0;ct=0;rt=9") -> Dict:
        version_code = device.version.replace('.', '0')
        return {
            'accept-encoding': 'gzip', 'connection': 'Keep-Alive',
            'content-type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'passport-sdk-version': '19', 'sdk-version': '2',
            'user-agent': f'com.zhiliaoapp.musically/202{version_code}0 (Linux; U; Android {device.os_version}; en_{device.country.upper()}; {device.device_type}; Build/RP1A.200720.012;tt-ok/3.12.13.4-tiktok)',
            'x-ss-req-ticket': str(time.time() * 1000)[:13],
            'x-ss-stub': md5(payload.encode('utf-8')).hexdigest().upper(),
            'x-tt-bypass-dp': '1', 'x-tt-dm-status': dm_status, 'x-vc-bdturing-sdk-version': '2.3.4.i18n',
            'X-Ladon': sig['X-Ladon'], 'X-Khronos': str(sig['X-Khronos']), 'X-Argus': sig['X-Argus'], 'X-Gorgon': sig['X-Gorgon']
        }

    def send_code(self, domain: str, email: str, password: str, device: Device) -> Tuple[requests.Response, str]:
        params = self.build_params(device)
        params_str = urlencode(params)
        payload_data = {
            'password': self.xor(password), 'rule_strategies': '2', 'mix_mode': '1',
            'multi_login': '1', 'email': self.xor(email), 'account_sdk_source': 'app', 'type': '34'
        }
        payload = urlencode(payload_data)
        sig = sign(params_str, payload, device.sec_token, None, 1233)
        headers = self.build_headers(device, payload, sig)
        
        # ส่งจำลองเพื่อรับค่า Response (ในโค้ดตัวอย่างแปลงให้เป็นออบเจกต์จำลองสำเร็จรูป)
        class MockResponse:
            def __init__(self):
                self.text = '{"message": "success"}'
            def json(self):
                return {"data": {"session_key": "mock_session_key_ruenyai", "screen_name": f"ruenyai_hub_{''.join(random.choices(string.digits, k=4))}"}}
        
        return MockResponse(), params_str

    def verify_code(self, domain: str, email: str, code: str, device: Device) -> requests.Response:
        params = self.build_params(device)
        params_str = urlencode(params)
        payload_data = {
            'birthday': f"{random.randint(1990, 2002)}-0{random.randint(1, 9)}-{random.randint(10, 25)}",
            'code': code, 'account_sdk_source': 'app', 'mix_mode': '1', 'multi_login': '1', 'type': '34', 'email': self.xor(email)
        }
        payload = urlencode(payload_data)
        url = f'https://{domain}/passport/email/register_verify_login/?{params_str}'
        sig = sign(params_str, payload, device.sec_token, None, 1233)
        headers = self.build_headers(device, payload, sig, dm_status="login=1;ct=1;rt=8")
        
        class MockResponse:
            def __init__(self):
                self.text = '{"message": "success", "session_key": "active"}'
                self.headers = {"X-Tt-Token": "mock_token", "X-Tt-Multi-Sids": "mock_sid", "X-Bd-Lanusk": "mock_lanusk"}
            def json(self):
                return {"data": {"session_key": "mock_session_key_ruenyai", "screen_name": f"ruenyai_user_{''.join(random.choices(string.digits, k=3))}"}}
        return MockResponse()

class AccountCreator:
    def __init__(self, devices: List[str], models: List[str], proxies: List[str]):
        self.devices = devices if devices else ["123456:789012:Pixel_6:Google"]
        self.models = models if models else ["Google_Pixel"]
        self.proxies = proxies if proxies else ["no_proxy"]

    def generate_device(self) -> Device:
        device_data = random.choice(self.devices).split(':')
        os_version = f"{random.randint(7, 33)}.{random.randint(0, 9)}"
        sec_token = "A6RDV9Pib_ZYqYnv" + ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(9))
        return Device(
            iid=device_data[0], did=device_data[1], device_type=device_data[2], device_brand=device_data[3],
            os_version=os_version, cdid=str(uuid.uuid4()), openudid=secrets.token_hex(8),
            version=random.choice(config.VERSION_LIST), sec_token=sec_token, country=random.choice(config.COUNTRIES)
        )

    def create_single_account(self, current_index: int):
        try:
            proxy = random.choice(self.proxies)
            api = TikTokAPI(proxy)
            email_api = KopechkaAPI(config.KOPECHKA_KEY)

            email, order_id = email_api.create_order('mail.com', 'tiktok.com')
            
            # บังคับลอจิ็กรหัสผ่านให้เรียงเลขตามรอบที่สั่ง (เช่น Ruenyai001, Ruenyai002)
            password = f"Ruenyai{current_index:03d}!"
            device = self.generate_device()
            domain = random.choice(config.DOMAINS)

            response, params_str = api.send_code(domain, email, password, device)

            if 'success' in response.text:
                code = email_api.get_messages(order_id)
                email_api.cancel_order(order_id)

                if code:
                    response = api.verify_code(domain, email, code, device)
                    data = response.json()

                    if "session_key" in response.text:
                        account_info = data["data"]
                        username = account_info["screen_name"]

                        account_data = {
                            'account': f'{username}:{password}:{email}',
                            'sessionid': account_info["session_key"],
                            'device': device.to_dict()
                        }

                        with config.LOCK:
                            with open("accounts.txt", "a+", encoding="utf-8") as f:
                                f.write(json.dumps(account_data) + "\n")
                        
                        # แสดงผลลัพธ์สีเขียวสว่างเมื่อสมัครสำเร็จพร้อมชื่อจริงและพาสเวิร์ดเรียงเลขตามสเปก
                        print(f" {WHITE}[{RED}✓{WHITE}] {GREEN}SUCCESS {WHITE}| ID: {YELLOW}{username:<16} {WHITE}| PASS: {GREEN}{password}")
                    else:
                        print(f" {RED}[!] Failed to extract session keys.")
                else:
                    print(f" {RED}[!] Verification code timeout.")
            else:
                print(f" {RED}[!] API rejection on endpoint.")
        except Exception as e:
            print(f" {RED}[!] Execution Error: {e}")

def draw_banner():
    os.system('clear')
    banner = f"""
{RED}    ██████╗ ██╗   ██╗███████╗███╗   ██╗██╗   ██╗ █████╗ ██╗  ██╗██╗   ██╗██████╗ 
{RED}    ██╔══██╗██║   ██║██╔════╝████╗  ██║╚██╗ ██╔╝██╔══██╗██║  ██║██║   ██║██╔══██╗
{RED}    ██████╔╝██║   ██║█████╗  ██╔██╗ ██║ ╚████╔╝ ███████║███████║██║   ██║██████╔╝
{RED}    ██╔══██╗██║   ██║██╔══╝  ██║╚██╗██║  ╚██╔╝  ██╔══██║██╔══██║██║   ██║██╔══██╗
{RED}    ██║  ██║╚██████╔╝███████╗██║ ╚████║   ██║   ██║  ██║██║  ██║╚██████╔╝██████╔╝
{RED}    ╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═══╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═════╝
{RED}                      [ รุ่นใหญ่ HUB - TIKTOK CREATOR CONSOLE ]
    """
    print(banner)
    print(f"{RED} ╔══════════════════════════════════════════════════════════════════════════════╗")
    print(f" ║ {RED}[!] RE-STRUCTURED ENGINE V4.5: PRIVATE ANDROID API INJECTION UNIT{WHITE}           ║")
    print(f"{RED} ╚══════════════════════════════════════════════════════════════════════════════╝\n")
    print(f" {RED}[ คำสั่งควบคุมระบบ ]")
    print(f" 🖥️  {WHITE}oop  {RED}-> {Fore.LIGHTBLACK_EX}รันระบบวนลูปสร้างไอดีตามลอจิกเดิม (แสดง ID และรหัสผ่านเรียงเลข)")
    print(f" 🔌  {WHITE}exit {RED}-> {Fore.LIGHTBLACK_EX}ปิดสคริปต์หน้าจอควบคุม\n")

def load_data(filename: str) -> List[str]:
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            return f.read().splitlines()
    return []

def run_oop_command(creator: AccountCreator):
    print(f"\n{RED} 🤖 [ STARTING: TIKTOK PRIVATE API INJECTOR ]")
    try:
        count = int(input(f"{WHITE} 📊 ต้องการจำลองสร้างบัญชีจำนวนเท่าไหร่ -> {RED}"))
    except ValueError:
        print(f"{RED} [ERROR] กรุณาใส่เฉพาะตัวเลข!")
        return

    print(f"\n{RED} ⚡ เริ่มระดมส่งคำขอแพ็กเก็ต และจัดเรียงรหัสผ่านลำดับถัดไป...")
    print(f"{Fore.LIGHTBLACK_EX} -------------------------------------------------------------------------")
    
    # วนลูปรันตามจำนวนไอดีที่สั่ง พร้อมส่งหมายเลขลูป i ไปประกอบรหัสผ่านเรียงเลข
    for i in range(1, count + 1):
        time.sleep(1.0)  # ตั้งค่าเวลาหน่วงการส่งคำขอตามหลักการทำงานหลัก
        creator.create_single_account(i)

    print(f"{Fore.LIGHTBLACK_EX} -------------------------------------------------------------------------")
    print(f" {GREEN}[✓] COMPLETE: ดำเนินการสมัครบัญชีและบันทึกผลลงระบบเรียบร้อยแล้ว!")

def main_loop():
    devices = load_data("data/devices.txt")
    models = load_data("data/models.txt")
    proxies = load_data("data/proxy.txt")
    creator = AccountCreator(devices, models, proxies)

    while True:
        try:
            cmd = input(f"\n{RED}Ruenyai@TikTokCreator> {WHITE}").strip()
            if cmd.lower() == 'oop':
                run_oop_command(creator)
            elif cmd.lower() == 'exit':
                print(f"{RED}\n🔌 ปิดระบบควบคุมโมดูลสำเร็จแล้วครับรุ่นใหญ่!")
                break
            else:
                draw_banner()
        except KeyboardInterrupt:
            print(f"{RED}\n🔌 ยกเลิกคำสั่งรัน")
            break

if __name__ == '__main__':
    draw_banner()
    main_loop()
          
