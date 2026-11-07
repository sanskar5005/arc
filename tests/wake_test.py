import time

from voice.wake_word import WakeWord

print("Model load ho raha hai...")
t0 = time.time()
wake = WakeWord()
print(f"Model load hua: {time.time() - t0:.1f}s")

for i in range(1, 4):
    print(f"\n[{i}/3] 'Hey ARC' bolo (30 sec tak wait)...")
    t1 = time.time()
    if wake.wait(timeout=30):
        print(f"Wake word pakda! ({time.time() - t1:.1f}s)")
    else:
        print("30 sec mein kuch nahi pakda.")
