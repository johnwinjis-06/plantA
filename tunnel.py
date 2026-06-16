"""
Creates a FREE public URL for your website at http://localhost:8000
----------------------------------------------------------------
FIRST TIME SETUP:
  1. Sign up FREE at: https://dashboard.ngrok.com/signup
  2. Get your token:  https://dashboard.ngrok.com/get-started/your-authtoken
  3. Run once:        ngrok config add-authtoken YOUR_TOKEN_HERE
  4. Then run:        python tunnel.py
----------------------------------------------------------------
"""
from pyngrok import ngrok, conf
import time
import sys

print("Starting public tunnel to http://localhost:8000 ...")

try:
    tunnel = ngrok.connect(8000, "http")

    public_url = tunnel.public_url
    if public_url.startswith("http://"):
        public_url = public_url.replace("http://", "https://", 1)

    print("\n" + "=" * 60)
    print("  PUBLIC LINK (share with ANYONE):")
    print(f"\n  Main Site    : {public_url}")
    print(f"  Contact Form : {public_url}/contact")
    print("\n" + "=" * 60)
    print("  Keep this window open. Link works as long as this runs.")
    print("  Press Ctrl+C to stop.\n")

    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print("\nTunnel stopped.")
    ngrok.kill()

except Exception as e:
    if "authtoken" in str(e).lower() or "4018" in str(e):
        print("\n" + "=" * 60)
        print("  ERROR: ngrok needs a FREE account token.")
        print("=" * 60)
        print("  1. Sign up FREE : https://dashboard.ngrok.com/signup")
        print("  2. Get token    : https://dashboard.ngrok.com/get-started/your-authtoken")
        print("  3. Run this     : ngrok config add-authtoken YOUR_TOKEN")
        print("  4. Re-run       : python tunnel.py")
        print("=" * 60)
    else:
        print(f"\nError: {e}")
    sys.exit(1)
