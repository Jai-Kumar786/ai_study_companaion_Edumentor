@echo off
python scripts/cleanup_test_data.py
python scripts/test_database_clean.py > test_results.txt 2>&1
type test_results.txt
