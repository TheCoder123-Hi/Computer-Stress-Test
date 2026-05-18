import multiprocessing
import random
import string
import subprocess
import threading
import time

from pynput.keyboard import Controller as KeyboardController
from pynput.mouse import Controller as MouseController


def get_available_memory_mac():
	"""Queries macOS sysctl to calculate free memory in bytes."""
	try:
		# Get system page size
		pagesize = int(subprocess.check_output(['sysctl', '-n', 'vm.pagesize']).strip())
		# Get number of completely free pages
		free_pages = int(subprocess.check_output(['sysctl', '-n', 'vm.page_free_count']).strip())
		return free_pages * pagesize
	except Exception:
		return 0


# 1. TARGET RAM CALCULATION
# 0.03025 GB = 32,480,256 bytes RESERVED_RAM_BYTES
RESERVED_RAM_BYTES = int(0.03025 * 1024 * 1024 * 1024)


def consume_ram():
	"""Consumes RAM until only the specified buffer remains."""
	print("[+] Allocating RAM blocks...")
	memory_hog = []
	while True:
		available = get_available_memory_mac()
		if available <= 0:
			break
		
		# Calculate how much we need to eat to hit our target buffer
		to_consume = available - RESERVED_RAM_BYTES
		if to_consume <= 0:
			break
		
		# Allocate in controlled 10MB chunks to avoid instant crash overshoot
		chunk_size = min(to_consume, 10 * 1024 * 1024)
		if chunk_size < 1024:
			break
		
		memory_hog.append(bytearray(chunk_size))
		time.sleep(0.01)  # Small pause to let kernel update numbers
	
	print(f"[+] RAM allocation holding. Target remaining: 0.03025 GB")
	# Keep the memory allocated by holding the thread open
	while True:
		time.sleep(1)


# 2. INPUT GENERATION FLOOD
def input_flood_worker():
	"""High-intensity thread that hammers inputs and cursor movements."""
	keyboard = KeyboardController()
	mouse = MouseController()
	
	keys_pool = string.ascii_letters + string.digits
	delay = 0.0001
	
	while True:
		try:
			# Pick a random alphanumeric character
			random_key = random.choice(keys_pool)
			
			# Press and release
			keyboard.press(random_key)
			keyboard.release(random_key)
			
			# Move mouse to a completely random screen coordinate (Assuming standard 1080p area)
			mouse.position = (random.randint(0, 1920), random.randint(0, 1080))
			
			# Attempt microsecond sleep
			time.sleep(delay)
		except Exception:
			pass


def start_multicore_engine():
	"""Spawns parallel threads inside a multi-core process framework."""
	threads = []
	# Spawn 4 parallel execution threads per CPU core
	for _ in range(4):
		t = threading.Thread(target = input_flood_worker, daemon = True)
		t.start()
		threads.append(t)
	
	# Keep the core process alive
	while True:
		time.sleep(1)


# 3. ORCHESTRATION ENGINE
if __name__ == '__main__':
	# Required setup for macOS multiprocessing environment compatibility
	multiprocessing.set_start_method('spawn', force = True)
	
	print("WARNING: Running this will likely require a hard hardware reset.")
	print("Starting in 5 seconds... Press Ctrl+C NOW to abort.")
	time.sleep(5)
	
	# Start the RAM Maximize routine in a dedicated background thread
	ram_thread = threading.Thread(target = consume_ram, daemon = True)
	ram_thread.start()
	
	# Detect available CPU cores
	cpu_cores = multiprocessing.cpu_count()
	print(f"[+] Spawning input flood across {cpu_cores} CPU cores...")
	
	processes = []
	for _ in range(cpu_cores):
		p = multiprocessing.Process(target = start_multicore_engine, daemon = True)
		p.start()
		processes.append(p)
	
	# Main process loop
	try:
		while True:
			time.sleep(1)
	except KeyboardInterrupt:
		print("\nShutting down engines.")