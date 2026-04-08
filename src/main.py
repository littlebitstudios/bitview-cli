import sys
import os
import yaml
import requests
from tabulate import tabulate

def main():
    if len(sys.argv) < 2:
        print("Provide a path to a YAML configuration file")
        exit(1)
    elif len(sys.argv) > 2:
        print("Too many arguments")
        exit(1)
    
    # Import configuration to variables
    configPath = sys.argv[1]
    if not os.path.exists(configPath):
        print("Invalid path or file doesn't exist")
        exit("1")
    
    config = {}
    with open(os.path.expanduser(configPath)) as f:
        config=yaml.safe_load(f)
    
    localCurrency:str = config.get("local-currency")
    inputFormat:str = config.get("input-format")
    wallets:list[dict] = config.get("wallets")
    
    # Validate configuration
    if inputFormat not in ['sats', 'btc']:
        print("input-format must be sats or btc")
        exit(1)
    
    exchangeRate = None
    try:
        exchangeRequest = requests.get(f"https://api.coinbase.com/v2/prices/BTC-{localCurrency}/spot")
        exchangeRequest.raise_for_status()
        exchangeData = exchangeRequest.json()
        exchangeRate = float(exchangeData.get("data", {}).get("amount"))
    except:
        print("Couldn't get exchange rate data. Table will be shown without fiat prices.")
        
    print(f"Exchange Rate: {exchangeRate:.2f} {localCurrency}")
    
    walletsTable = None
    totalBtcAmount = 0
    totalFiatAmount = 0
     
    if exchangeRate:
        walletsTable = [['Name', 'Type', 'BTC Amount', 'Fiat Amount']]
        for wallet in wallets:
            btcAmount = wallet.get("btc-amount")
            totalBtcAmount += btcAmount
            
            if inputFormat == "sats":
                btcAmount = btcAmount/100000000
            
            fiatAmount = btcAmount*exchangeRate
            totalFiatAmount += fiatAmount
            
            walletsTable.append([wallet.get('name'), wallet.get('type'), f'{wallet.get('btc-amount')} {inputFormat}', f'{fiatAmount:.2f} {localCurrency}'])
    else:
        walletsTable = [['Name', 'Type', 'BTC Amount']]
        for wallet in wallets:
            walletsTable.append([wallet.get('name'), wallet.get('type'), f'{wallet.get('btc-amount')} {inputFormat}'])
    
    print()
    print(tabulate(walletsTable, headers = "firstrow"))
    print()
    print(f"Total amounts: {totalBtcAmount} {inputFormat} / {totalFiatAmount:.2f} {localCurrency}")

if __name__ == "__main__":
    main()
