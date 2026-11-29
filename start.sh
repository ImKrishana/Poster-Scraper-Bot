#!/bin/bash

python3 update.py
python3 cron_boot.py &
exec python3 -m bot
