#!/bin/bash
clear
echo -e "\033[1;31mกำลังเริ่มประกอบสร้างระบบ รุ่นใหญ่ HUB (TikTok Multi Engine)..."
sleep 1
mkdir -p data
touch data/devices.txt data/models.txt data/proxy.txt
pip install -r requirements.txt
clear
python main.py
