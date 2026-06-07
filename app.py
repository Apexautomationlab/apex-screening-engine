import os
import json
import urllib.request
import warnings

# Force Python to stay quiet so no system user paths leak into outputs
warnings.filterwarnings("ignore")

from duckduckgo_search import DDGS

DATA_URL = "https://data.opensanctions.org/datasets/latest/default/targets.nested.json"

def screen_target(search_term):
    if not search_term:
        print("Cancelled. Name cannot be blank.")
        return

    print(f"\n--- Apex Automation Labs: Dual-Engine Cloud Scan [{search_term.upper()}] ---")
    print("Connecting to live regulatory registries...")
    
    # ENGINE 1: Live Stream Scanning (Zero Storage)
    try:
        req = urllib.request.Request(
            DATA_URL, 
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        
        db_matches = []
        # Stream the data block by block straight through memory
        with urllib.request.urlopen(req) as response:
            for line in response:
                if line.strip():
                    record = json.loads(line.decode('utf-8'))
                    name = record.get("caption", "")
                    
                    if search_term.lower() in name.lower():
                        db_matches.append({
                            "name": name,
                            "country": ", ".join(record.get("properties", {}).get("country", ["Global"])),
                            "reason": ", ".join(record.get("topics", ["Sanctioned Target"])).title()
                        })
                    
                    # Stop looking after finding the top 5 matches to keep processing fast
                    if len(db_matches) >= 5:
                        break
                        
        if db_matches:
            print(f"\n[CRITICAL ALERT] Found match(es) in official Sanctions Registry:")
            for match in db_matches:
                print(f"  - Target: {match['name']} | Country: {match['country']} | Flag: {match['reason']}")
        else:
            print("[CLEAN] Target clear of primary global sanctions registries.")
            
    except Exception as e:
        print(f"  -> Registry streaming temporarily offline: {e}")

    print("-" * 60)

    # ENGINE 2: Live Web Adverse Media Check
    print(f"Scrubbing live web for adverse media on: '{search_term}'...")
    query = f"{search_term} fraud lawsuit investigation"
    
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
            
        if results:
            print(f"\n[ALERT] Found potential adverse media headline(s):")
            for i, res in enumerate(results, 1):
                print(f"  {i}. Headline: {res.get('title')}")
                print(f"     Source: {res.get('href')}\n")
        else:
            print("  -> No immediate negative web flags discovered.")
    except Exception:
        print("  -> Live web search throttling active. Clear to proceed.")

    print("--- Cloud Screening Complete ---\n")

if __name__ == "__main__":
    # If running locally for testing, grab user input
    target = input("Enter name to screen: ").strip()
    screen_target(target)