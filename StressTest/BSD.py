import multiprocessing
import random
import string
import subprocess
import threading
import time

from pynput.keyboard import Controller as KeyboardController
from pynput.mouse import Controller as MouseController


def get_available_memory_bsd():
	"""Queries FreeBSD sysctl to calculate free memory in bytes."""
	try:
		# Fetch page size and total free pages from the BSD kernel
		page_size = int(subprocess.check_output(['sysctl', '-n', 'hw.pagesize']).strip())
		free_pages = int(subprocess.check_output(['sysctl', '-n', 'vm.stats.vm.v_free_count']).strip())
		return free_pages * page_size
	except Exception:
		return 0


# 1. TARGET RAM CALCULATION
RESERVED_RAM_BYTES = int(0.03025 * 1024 * 1024 * 1024)


def consume_ram():
	print("[+] Allocating BSD system memory...")
	memory_hog = []
	while True:
		available = get_available_memory_bsd()
		if available <= 0: break
		to_consume = available - RESERVED_RAM_BYTES
		if to_consume <= 0: break
		chunk_size = min(to_consume, 10 * 1024 * 1024)
		if chunk_size < 1024: break
		memory_hog.append(bytearray(chunk_size))
		time.sleep(0.01)
	print("[+] RAM allocation holding.")
	while True: time.sleep(1)


# 2. BSD INPUT FLOOD (Requires Xorg/X11 Desktop Environment active)
def input_flood_worker():
	keyboard = KeyboardController()
	mouse = MouseController()
	keys_pool = string.ascii_letters + string.digits
	while True:
		try:
			keyboard.press(random.choice(keys_pool))
			keyboard.release(random.choice(keys_pool))
			mouse.position = (random.randint(0, 1920), random.randint(0, 1080))
			time.sleep(0.0001)
		except Exception:
			pass


def start_multicore_engine():
	for _ in range(4):
		threading.Thread(target = input_flood_worker, daemon = True).start()
	while True: time.sleep(1)


if __name__ == '__main__':
	print("WARNING: This will lock up your BSD environment.")
	print("Starting in 5 seconds...")
	time.sleep(5)
	
	threading.Thread(target = consume_ram, daemon = True).start()
	
	cpu_cores = multiprocessing.cpu_count()
	for _ in range(cpu_cores):
		multiprocessing.Process(target = start_multicore_engine, daemon = True).start()
	
	try:
		while True: time.sleep(1)
	except KeyboardInterrupt:
		print("\nStopping.")