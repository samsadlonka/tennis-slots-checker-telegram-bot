#!/bin/bash
# Стартовый скрипт для запуска HTTP заглушки и бота

echo "Starting HTTP stub server..."
python http_stub.py &
STUB_PID=$!

echo "HTTP stub server started with PID: $STUB_PID"
echo "Waiting 30 seconds before starting the bot..."
sleep 30

echo "Stopping HTTP stub server (PID: $STUB_PID)..."
kill $STUB_PID 2>/dev/null || true

echo "Starting Telegram bot..."
exec python interactive_bot.py

