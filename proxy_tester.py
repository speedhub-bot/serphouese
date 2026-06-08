#!/usr/bin/env python3
"""
Standalone proxy tester and validator for residential proxies.
Tests multiple proxy formats and validates functionality.
"""

import requests
import time
import concurrent.futures
from typing import List, Dict, Tuple
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ProxyTester:
    def __init__(self):
        self.test_urls = [
            'http://httpbin.org/ip',
            'https://api.ipify.org?format=json',
            'http://ip-api.com/json',
            'https://ipinfo.io/json'
        ]
    
    def parse_proxy_formats(self, proxy_string: str) -> List[Dict[str, str]]:
        """Parse different proxy formats and return all possible configurations."""
        formats = []
        
        try:
            # Standard format: host:port:username:password
            parts = proxy_string.split(':')
            if len(parts) >= 4:
                host, port = parts[0], parts[1]
                username = parts[2]
                password = ':'.join(parts[3:])  # Handle passwords with colons
                
                # HTTP/HTTPS proxy
                http_config = {
                    'type': 'http',
                    'host': host,
                    'port': port,
                    'username': username,
                    'password': password,
                    'proxy_url': f'http://{username}:{password}@{host}:{port}',
                    'proxies': {
                        'http': f'http://{username}:{password}@{host}:{port}',
                        'https': f'http://{username}:{password}@{host}:{port}'
                    }
                }
                formats.append(http_config)
                
                # SOCKS5 proxy
                socks5_config = {
                    'type': 'socks5',
                    'host': host,
                    'port': port,
                    'username': username,
                    'password': password,
                    'proxy_url': f'socks5://{username}:{password}@{host}:{port}',
                    'proxies': {
                        'http': f'socks5://{username}:{password}@{host}:{port}',
                        'https': f'socks5://{username}:{password}@{host}:{port}'
                    }
                }
                formats.append(socks5_config)
                
        except Exception as e:
            logger.error(f"Error parsing proxy {proxy_string}: {e}")
        
        return formats
    
    def test_single_proxy(self, proxy_config: Dict[str, str], timeout: int = 10) -> Tuple[bool, Dict]:
        """Test a single proxy configuration."""
        result = {
            'proxy': proxy_config['proxy_url'],
            'type': proxy_config['type'],
            'working': False,
            'ip': None,
            'country': None,
            'city': None,
            'response_time': None,
            'error': None
        }
        
        start_time = time.time()
        
        try:
            # Test with multiple URLs
            for url in self.test_urls:
                try:
                    response = requests.get(
                        url,
                        proxies=proxy_config['proxies'],
                        timeout=timeout,
                        headers={
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                        }
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        result['working'] = True
                        result['ip'] = data.get('ip', data.get('query', 'unknown'))
                        result['country'] = data.get('country', data.get('countryCode', 'unknown'))
                        result['city'] = data.get('city', 'unknown')
                        result['response_time'] = round(time.time() - start_time, 2)
                        return True, result
                        
                except requests.exceptions.RequestException as e:
                    continue
                    
        except Exception as e:
            result['error'] = str(e)
        
        return False, result
    
    def test_proxy_list(self, proxy_list: List[str], max_workers: int = 5) -> List[Dict]:
        """Test multiple proxies concurrently."""
        all_results = []
        
        # Parse all proxy formats
        all_configs = []
        for proxy_string in proxy_list:
            configs = self.parse_proxy_formats(proxy_string)
            all_configs.extend(configs)
        
        logger.info(f"Testing {len(all_configs)} proxy configurations...")
        
        # Test proxies concurrently
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_config = {
                executor.submit(self.test_single_proxy, config): config 
                for config in all_configs
            }
            
            for future in concurrent.futures.as_completed(future_to_config):
                config = future_to_config[future]
                try:
                    working, result = future.result()
                    all_results.append(result)
                    
                    if working:
                        logger.info(f"✅ {config['type'].upper()}: {result['proxy']} -> {result['ip']} ({result['country']})")
                    else:
                        logger.warning(f"❌ {config['type'].upper()}: {config['proxy_url']} - {result.get('error', 'Failed')}")
                        
                except Exception as e:
                    logger.error(f"❌ {config['proxy_url']}: {e}")
        
        return all_results
    
    def get_working_proxies(self, results: List[Dict]) -> List[Dict]:
        """Filter and return only working proxies."""
        working = [r for r in results if r['working']]
        logger.info(f"📊 Summary: {len(working)}/{len(results)} proxies working")
        
        # Sort by response time
        working.sort(key=lambda x: x['response_time'] or 999)
        
        return working
    
    def save_results(self, results: List[Dict], filename: str = 'proxy_test_results.json'):
        """Save test results to JSON file."""
        import json
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        logger.info(f"📁 Results saved to {filename}")


def main():
    # Your provided proxy list
    PROXY_LIST = [
        "geo.iproyal.com:12321:eunC8pGYtdXnVQsA:WykMYfKrD7dOStCh_country-sk",
        "gate.decodo.com:7000:user-sp9az8usep-country-us-city-los_angeles-session-1-sessionduration-60:kwUMed36iFlT1r~5bv",
        "geo.iproyal.com:12321:3KczVJRPx3Q3Eynw:B5VXNP6vnulAFqGF_country-us_city-irvine",
        "proxy1.z.hspv.nrw.de:8888:s070326:MarciePfote4!",
        "proxy1.z.hspv.nrw.de:8888:s074938:Avs1avs!",
    ]
    
    print("🌐 Proxy Testing Suite")
    print("=====================")
    
    tester = ProxyTester()
    
    # Test all proxies
    results = tester.test_proxy_list(PROXY_LIST)
    
    # Get working proxies
    working_proxies = tester.get_working_proxies(results)
    
    # Display best proxies
    if working_proxies:
        print(f"\n🎯 Top Working Proxies:")
        print("=" * 50)
        for i, proxy in enumerate(working_proxies[:5], 1):
            print(f"{i}. {proxy['type'].upper()}: {proxy['ip']} ({proxy['country']}) - {proxy['response_time']}s")
    else:
        print("❌ No working proxies found")
    
    # Save results
    tester.save_results(results)


if __name__ == "__main__":
    main()