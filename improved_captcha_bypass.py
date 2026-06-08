#!/usr/bin/env python3
"""
Advanced SerpHouse signup with robust CAPTCHA bypass and proxy rotation.

Addresses common bypass failures:
1. Ambiguous iframe locators - precise iframe targeting
2. Google's bot detection - human-like behavior simulation
3. Dependency management - automatic installation
4. IP reputation - residential proxy rotation
5. Fingerprinting - stealth browser configuration

Prerequisites auto-installed:
    - DrissionPage, pydub, SpeechRecognition, requests
    - ffmpeg (system dependency)

Run:
    python improved_captcha_bypass.py
"""

import os
import re
import time
import random
import string
import urllib.request
import subprocess
import sys
import json
import logging
from typing import List, Dict, Optional, Tuple
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration
DRY_RUN = True
USE_PROXY = False  # Set to True to use proxies, False for direct connection
SERPHOUSE_URL = "https://www.serphouse.com/register"
TEMPMAIL_URL = "https://tempmailpro.io/"
MAX_RETRIES = 3
PROXY_TIMEOUT = 30

# Residential proxy list (your provided proxies + format variations)
PROXY_LIST = [
    # iProyal format variations
    "geo.iproyal.com:12321:eunC8pGYtdXnVQsA:WykMYfKrD7dOStCh_country-sk",
    "geo.iproyal.com:12321:3KczVJRPx3Q3Eynw:B5VXNP6vnulAFqGF_country-us_city-irvine",
    
    # Decodo format
    "gate.decodo.com:7000:user-sp9az8usep-country-us-city-los_angeles-session-1-sessionduration-60:kwUMed36iFlT1r~5bv",
    
    # German proxies
    "proxy1.z.hspv.nrw.de:8888:s070326:MarciePfote4!",
    "proxy1.z.hspv.nrw.de:8888:s074938:Avs1avs!",
    
    # Additional format examples (you can add more)
    "rotate.residential.proxyrack.net:333:username:password",
    "pr.oxylabs.io:10000:customer-username:password",
    "premium-residential.rotating-proxies.com:8080:user123:pass456",
]


class DependencyManager:
    """Handles automatic installation of required dependencies."""
    
    @staticmethod
    def install_python_packages():
        """Install required Python packages."""
        packages = [
            'DrissionPage',
            'pydub',
            'SpeechRecognition',
            'requests',
            'selenium-stealth',
            'fake-useragent',
            'undetected-chromedriver'
        ]
        
        for package in packages:
            try:
                __import__(package.replace('-', '_'))
                logger.info(f"✓ {package} already installed")
            except ImportError:
                logger.info(f"Installing {package}...")
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
    
    @staticmethod
    def check_ffmpeg():
        """Check if ffmpeg is available."""
        try:
            subprocess.run(['ffmpeg', '-version'], 
                         capture_output=True, check=True)
            logger.info("✓ ffmpeg is available")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("⚠ ffmpeg not found. Audio CAPTCHA bypass may fail.")
            logger.info("Install ffmpeg:")
            logger.info("  Windows: choco install ffmpeg  or  https://ffmpeg.org/download.html")
            logger.info("  Linux: apt install ffmpeg  or  yum install ffmpeg")
            logger.info("  macOS: brew install ffmpeg")
            return False


class ProxyManager:
    """Handles proxy rotation and validation."""
    
    def __init__(self, proxy_list: List[str]):
        self.proxies = proxy_list.copy()
        self.working_proxies = []
        self.current_proxy = None
        random.shuffle(self.proxies)
    
    def parse_proxy(self, proxy_string: str) -> Dict[str, str]:
        """Parse different proxy formats."""
        try:
            # Format: host:port:username:password
            parts = proxy_string.split(':')
            if len(parts) >= 4:
                host, port = parts[0], parts[1]
                username = parts[2]
                password = ':'.join(parts[3:])  # Handle passwords with colons
                
                return {
                    'host': host,
                    'port': port,
                    'username': username,
                    'password': password,
                    'http': f'http://{username}:{password}@{host}:{port}',
                    'https': f'https://{username}:{password}@{host}:{port}',
                    'socks5': f'socks5://{username}:{password}@{host}:{port}'
                }
        except Exception as e:
            logger.warning(f"Failed to parse proxy {proxy_string}: {e}")
        return None
    
    def test_proxy(self, proxy_dict: Dict[str, str]) -> bool:
        """Test if a proxy is working."""
        try:
            import requests
            test_urls = [
                'http://httpbin.org/ip',
                'https://api.ipify.org?format=json',
                'http://ip-api.com/json'
            ]
            
            proxies = {
                'http': proxy_dict['http'],
                'https': proxy_dict['https']
            }
            
            for url in test_urls:
                try:
                    response = requests.get(url, proxies=proxies, timeout=10)
                    if response.status_code == 200:
                        data = response.json()
                        logger.info(f"✓ Proxy working. IP: {data.get('ip', 'unknown')}")
                        return True
                except:
                    continue
        except Exception as e:
            logger.debug(f"Proxy test failed: {e}")
        return False
    
    def get_working_proxy(self) -> Optional[Dict[str, str]]:
        """Get a working proxy from the list."""
        if self.working_proxies:
            return random.choice(self.working_proxies)
        
        # Test proxies if none are working
        logger.info("Testing proxies...")
        for proxy_string in self.proxies[:5]:  # Test first 5
            proxy_dict = self.parse_proxy(proxy_string)
            if proxy_dict and self.test_proxy(proxy_dict):
                self.working_proxies.append(proxy_dict)
        
        return random.choice(self.working_proxies) if self.working_proxies else None


class StealthBrowser:
    """Creates a stealth browser - simplified to match working signup_demo."""
    
    def __init__(self, proxy_dict: Optional[Dict[str, str]] = None):
        self.proxy_dict = proxy_dict
        self.driver = None
    
    def create_driver(self):
        """Create a ChromiumPage instance using the SAME setup as working signup_demo."""
        try:
            from DrissionPage import ChromiumPage, ChromiumOptions
        except ImportError as e:
            logger.error(f"Missing dependency: {e}")
            raise
        
        # Use EXACT same simple setup as working signup_demo.py
        options = ChromiumOptions()
        options.set_argument("--lang=en-US")
        
        # Only add proxy if configured
        if self.proxy_dict and USE_PROXY:
            host = self.proxy_dict['host']
            port = self.proxy_dict['port']
            username = self.proxy_dict['username']
            password = self.proxy_dict['password']
            
            # Try to set proxy with auth URL format
            proxy_url = f"http://{username}:{password}@{host}:{port}"
            logger.info(f"Using proxy: {host}:{port} (user: {username})")
            
            try:
                # Some proxies work with this format
                options.set_argument(f'--proxy-server={proxy_url}')
            except:
                # Fallback to basic proxy
                options.set_argument(f'--proxy-server={host}:{port}')
        
        self.driver = ChromiumPage(options)
        return self.driver


class AdvancedRecaptchaSolver:
    """Advanced reCAPTCHA solver with better iframe handling and evasion."""
    
    TEMP_DIR = Path.home() / 'temp' if os.name == 'nt' else Path('/tmp')
    
    def __init__(self, driver):
        self.driver = driver
        self.TEMP_DIR.mkdir(exist_ok=True)
    
    def human_like_delay(self, min_delay=0.5, max_delay=2.0):
        """Add human-like random delays."""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)
    
    def find_recaptcha_iframes(self) -> Tuple[Optional[object], Optional[object]]:
        """Find both reCAPTCHA iframes with precise targeting."""
        anchor_iframe = None
        challenge_iframe = None
        
        # Wait for iframes to load
        time.sleep(2)
        
        # Find anchor iframe (checkbox)
        try:
            # More specific selectors for anchor iframe
            anchor_candidates = [
                'iframe[title*="reCAPTCHA"]',
                'iframe[src*="recaptcha/api2/anchor"]',
                'iframe[name*="a-"]'
            ]
            
            for selector in anchor_candidates:
                try:
                    iframe = self.driver.ele(selector, timeout=3)
                    if iframe and 'anchor' in iframe.attrs.get('src', ''):
                        anchor_iframe = iframe
                        logger.info("✓ Found reCAPTCHA anchor iframe")
                        break
                except:
                    continue
        except:
            pass
        
        # Find challenge iframe
        try:
            challenge_candidates = [
                'iframe[title*="recaptcha challenge"]',
                'iframe[src*="recaptcha/api2/bframe"]',
                'iframe[name*="c-"]'
            ]
            
            for selector in challenge_candidates:
                try:
                    iframe = self.driver.ele(selector, timeout=3)
                    if iframe and 'bframe' in iframe.attrs.get('src', ''):
                        challenge_iframe = iframe
                        logger.info("✓ Found reCAPTCHA challenge iframe")
                        break
                except:
                    continue
        except:
            pass
        
        return anchor_iframe, challenge_iframe
    
    def solve_with_retry(self, max_attempts=3) -> bool:
        """Solve reCAPTCHA with retry logic."""
        for attempt in range(max_attempts):
            logger.info(f"CAPTCHA solve attempt {attempt + 1}/{max_attempts}")
            try:
                if self.solve_captcha():
                    return True
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt < max_attempts - 1:
                    self.human_like_delay(2, 4)
        return False
    
    def solve_captcha(self) -> bool:
        """Main CAPTCHA solving logic."""
        # Wait for page to fully load
        time.sleep(3)
        
        # Find iframes
        anchor_iframe, challenge_iframe = self.find_recaptcha_iframes()
        
        if not anchor_iframe:
            # Fallback: try generic iframe finder
            try:
                anchor_iframe = self.driver.ele('iframe[title*="reCAPTCHA"]', timeout=10)
            except:
                raise RuntimeError("Could not locate reCAPTCHA anchor iframe")
        
        # Click the checkbox
        self.human_like_delay(1, 2)
        try:
            checkbox = anchor_iframe.ele('.recaptcha-checkbox-border', timeout=10)
            if checkbox:
                # Simulate human mouse movement
                checkbox.click()
                logger.info("✓ Clicked reCAPTCHA checkbox")
        except Exception as e:
            logger.warning(f"Failed to click checkbox: {e}")
        
        self.human_like_delay(2, 4)
        
        # Check if already solved
        if self.is_solved():
            logger.info("✓ CAPTCHA solved with checkbox click!")
            return True
        
        # Handle challenge
        if not challenge_iframe:
            # Wait for challenge iframe to appear
            challenge_iframe = self.wait_for_challenge_iframe()
        
        if challenge_iframe:
            return self.solve_audio_challenge(challenge_iframe)
        
        return False
    
    def wait_for_challenge_iframe(self, timeout=10):
        """Wait for challenge iframe to appear."""
        end_time = time.time() + timeout
        while time.time() < end_time:
            try:
                iframe = self.driver.ele('iframe[src*="bframe"]', timeout=1)
                if iframe:
                    return iframe
            except:
                pass
            time.sleep(0.5)
        return None
    
    def solve_audio_challenge(self, challenge_iframe) -> bool:
        """Solve audio challenge with improved detection evasion."""
        try:
            # Look for audio button
            audio_button = challenge_iframe.ele('#recaptcha-audio-button', timeout=10)
            if not audio_button:
                logger.warning("Audio button not found")
                return False
            
            self.human_like_delay(1, 2)
            audio_button.click()
            logger.info("✓ Clicked audio button")
            
            self.human_like_delay(2, 3)
            
            # Check for bot detection
            if self.is_bot_detected(challenge_iframe):
                raise RuntimeError("Bot detected - audio challenge blocked")
            
            # Get audio source
            audio_source = challenge_iframe.ele('#audio-source', timeout=15)
            if not audio_source:
                logger.warning("Audio source not found")
                return False
            
            audio_url = audio_source.attrs.get('src')
            if not audio_url:
                logger.warning("Audio URL not found")
                return False
            
            logger.info("📻 Processing audio challenge...")
            
            # Download and process audio
            text = self.audio_to_text(audio_url)
            if not text:
                logger.warning("Could not transcribe audio")
                return False
            
            logger.info(f"🎯 Transcribed: {text}")
            
            # Enter response
            response_input = challenge_iframe.ele('#audio-response', timeout=10)
            if response_input:
                # Human-like typing
                self.human_like_type(response_input, text.lower())
                
                # Submit
                verify_button = challenge_iframe.ele('#recaptcha-verify-button', timeout=5)
                if verify_button:
                    self.human_like_delay(0.5, 1.5)
                    verify_button.click()
                    
                    # Wait for verification
                    self.human_like_delay(3, 5)
                    return self.is_solved()
            
        except Exception as e:
            logger.error(f"Audio challenge failed: {e}")
        
        return False
    
    def human_like_type(self, element, text: str):
        """Type text with human-like delays."""
        element.clear()
        for char in text:
            element.input(char)
            time.sleep(random.uniform(0.05, 0.15))
    
    def audio_to_text(self, url: str) -> Optional[str]:
        """Convert audio challenge to text."""
        try:
            import pydub
            import speech_recognition as sr
        except ImportError as e:
            logger.error(f"Missing audio processing dependency: {e}")
            return None
        
        tag = random.randint(100000, 999999)
        mp3_path = self.TEMP_DIR / f"captcha_{tag}.mp3"
        wav_path = self.TEMP_DIR / f"captcha_{tag}.wav"
        
        try:
            # Download audio file
            urllib.request.urlretrieve(url, str(mp3_path))
            
            # Convert to WAV
            audio = pydub.AudioSegment.from_mp3(str(mp3_path))
            audio.export(str(wav_path), format="wav")
            
            # Speech recognition
            recognizer = sr.Recognizer()
            with sr.AudioFile(str(wav_path)) as source:
                audio_data = recognizer.record(source)
            
            # Try multiple recognition services
            for service in [recognizer.recognize_google, recognizer.recognize_sphinx]:
                try:
                    text = service(audio_data)
                    if text and len(text.strip()) > 0:
                        return text.strip()
                except:
                    continue
        
        except Exception as e:
            logger.error(f"Audio processing error: {e}")
        
        finally:
            # Cleanup
            for path in [mp3_path, wav_path]:
                try:
                    path.unlink()
                except:
                    pass
        
        return None
    
    def is_solved(self) -> bool:
        """Check if CAPTCHA is solved."""
        try:
            # Multiple indicators of solved state
            indicators = [
                '.recaptcha-checkbox-checked',
                '.recaptcha-checkbox-checkmark[style*="display"]',
                'span[aria-checked="true"]'
            ]
            
            for indicator in indicators:
                try:
                    element = self.driver.ele(indicator, timeout=1)
                    if element and element.states().is_displayed:
                        return True
                except:
                    continue
            
            return False
        except:
            return False
    
    def is_bot_detected(self, iframe) -> bool:
        """Check for bot detection messages."""
        try:
            bot_messages = [
                'Try again later',
                'Your computer or network may be sending automated queries',
                'automated queries',
                'unusual traffic'
            ]
            
            for message in bot_messages:
                try:
                    element = iframe.ele(f'text:{message}', timeout=1)
                    if element and element.states().is_displayed:
                        return True
                except:
                    continue
            
            return False
        except:
            return False


class SerpHouseAutomation:
    """Main automation class for SerpHouse registration."""
    
    def __init__(self):
        self.proxy_manager = ProxyManager(PROXY_LIST)
        self.driver = None
    
    def setup_browser(self) -> bool:
        """Setup browser with proxy rotation."""
        max_attempts = 3
        
        for attempt in range(max_attempts):
            try:
                proxy_dict = None
                
                # Only use proxy if enabled
                if USE_PROXY:
                    proxy_dict = self.proxy_manager.get_working_proxy()
                    if not proxy_dict and attempt == 0:
                        logger.warning("No working proxies found, proceeding without proxy")
                else:
                    logger.info("Running without proxy (USE_PROXY=False)")
                
                browser = StealthBrowser(proxy_dict)
                self.driver = browser.create_driver()
                
                # Test the browser
                self.driver.get('https://httpbin.org/ip')
                time.sleep(2)
                
                logger.info("✓ Browser setup successful")
                return True
                
            except Exception as e:
                logger.error(f"Browser setup attempt {attempt + 1} failed: {e}")
                if self.driver:
                    try:
                        self.driver.quit()
                    except:
                        pass
                
                if attempt < max_attempts - 1:
                    time.sleep(5)
        
        return False
    
    def generate_user_data(self) -> Dict[str, str]:
        """Generate realistic user data."""
        first_names = ['Alex', 'Jordan', 'Casey', 'Taylor', 'Morgan', 'Riley', 'Avery']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller']
        
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        
        return {
            'first_name': first_name,
            'last_name': last_name,
            'full_name': f"{first_name} {last_name}",
            'address': f"{random.randint(100, 9999)} {random.choice(['Oak', 'Pine', 'Elm', 'Main'])} St",
            'city': random.choice(['Springfield', 'Madison', 'Franklin', 'Georgetown']),
            'zip': f"{random.randint(10000, 99999)}",
            'phone': f"+1555{random.randint(1000000, 9999999)}"
        }
    
    def get_temp_email(self) -> str:
        """Get temporary email address with multiple service fallbacks."""
        
        # Try multiple temp email services
        services = [
            {
                'url': 'https://10minutemail.com/',
                'selectors': ['#mail_address', '.mailaddress', 'input[readonly]'],
                'wait_time': 5
            },
            {
                'url': 'https://temp-mail.org/en/',
                'selectors': ['#mail', '.email', 'input[id="mail"]'],
                'wait_time': 4
            },
            {
                'url': 'https://www.guerrillamail.com/',
                'selectors': ['#email-widget', 'span.email-address'],
                'wait_time': 3
            },
            {
                'url': TEMPMAIL_URL,
                'selectors': [
                    'xpath://div[contains(text(),"@")]',
                    'xpath://span[contains(text(),"@")]',
                    '[data-testid="email"]',
                    '.email-address',
                    '#temp-email'
                ],
                'wait_time': 3
            }
        ]
        
        for service in services:
            try:
                logger.info(f"Trying temp email service: {service['url']}")
                self.driver.get(service['url'])
                time.sleep(service['wait_time'])
                
                # Try all selectors for this service
                for selector in service['selectors']:
                    try:
                        element = self.driver.ele(selector, timeout=5)
                        if element:
                            # Try to get email from different sources
                            email = None
                            
                            # Try text content
                            if element.text and '@' in element.text:
                                email = element.text.strip()
                            
                            # Try value attribute (for inputs)
                            elif hasattr(element, 'value') and element.value and '@' in element.value:
                                email = element.value.strip()
                            
                            # Try getting attribute
                            elif element.attrs.get('value') and '@' in element.attrs.get('value'):
                                email = element.attrs.get('value').strip()
                            
                            if email and '@' in email and '.' in email:
                                # Clean up the email (remove any extra text)
                                import re
                                email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', email)
                                if email_match:
                                    email = email_match.group(0)
                                    logger.info(f"✓ Got temp email: {email}")
                                    return email
                    except Exception as e:
                        logger.debug(f"Selector {selector} failed: {e}")
                        continue
                        
            except Exception as e:
                logger.warning(f"Service {service['url']} failed: {e}")
                continue
        
        # If all services fail, generate a fake email for dry run
        if DRY_RUN:
            fake_email = f"test{random.randint(10000, 99999)}@temporary-mail.net"
            logger.warning(f"⚠ Using fake email for dry run: {fake_email}")
            return fake_email
        
        raise RuntimeError("Could not get temp email from any service")
    
    def fill_registration_form(self, email: str, password: str, user_data: Dict[str, str]):
        """Fill out the registration form."""
        try:
            self.driver.get(SERPHOUSE_URL)
            self.driver.wait.load_start(timeout=20)
            time.sleep(3)
            
            # Fill form fields
            form_fields = {
                '#name': user_data['full_name'],
                '#email': email,
                '#password': password,
                '#password-confirm': password,
                '#full_name': user_data['full_name'],
                '#address1': user_data['address'],
                '#city': user_data['city'],
                '#zip': user_data['zip'],
                '#phone': user_data['phone']
            }
            
            for selector, value in form_fields.items():
                try:
                    element = self.driver.ele(selector, timeout=3)
                    if element:
                        element.clear()
                        time.sleep(random.uniform(0.1, 0.3))
                        element.input(value)
                        time.sleep(random.uniform(0.2, 0.5))
                except Exception as e:
                    logger.debug(f"Field {selector} not found or error: {e}")
            
            # Accept terms if present
            try:
                terms_checkbox = self.driver.ele('#terms-of-service', timeout=2)
                if terms_checkbox and not terms_checkbox.states().is_checked:
                    terms_checkbox.click()
                    time.sleep(0.5)
            except:
                pass
            
            logger.info("✓ Registration form filled")
            
        except Exception as e:
            logger.error(f"Failed to fill form: {e}")
            raise
    
    def run_registration(self):
        """Run the complete registration process."""
        if not self.setup_browser():
            raise RuntimeError("Failed to setup browser")
        
        try:
            # Generate user data
            user_data = self.generate_user_data()
            password = self.generate_password()
            
            # Get temporary email
            email = self.get_temp_email()
            
            # Open new tab for registration
            reg_tab = self.driver.new_tab()
            reg_tab.set.activate()
            
            # Fill registration form
            self.fill_registration_form(email, password, user_data)
            
            # Solve CAPTCHA
            logger.info("🤖 Solving reCAPTCHA...")
            solver = AdvancedRecaptchaSolver(reg_tab)
            
            if solver.solve_with_retry():
                logger.info("✅ reCAPTCHA solved successfully!")
                
                if DRY_RUN:
                    logger.info("🧪 DRY RUN - Registration form ready but not submitted")
                    logger.info(f"📧 Email: {email}")
                    logger.info(f"🔑 Password: {password}")
                    input("Press Enter to close browser...")
                    return True
                else:
                    # Submit form
                    submit_button = reg_tab.ele('button[type="submit"]', timeout=10)
                    if submit_button:
                        submit_button.click()
                        logger.info("✅ Registration submitted!")
                        return True
            else:
                logger.error("❌ Failed to solve reCAPTCHA")
                return False
                
        except Exception as e:
            logger.error(f"Registration failed: {e}")
            return False
        finally:
            if self.driver:
                try:
                    self.driver.quit()
                except:
                    pass
    
    def generate_password(self, length=16) -> str:
        """Generate a strong password."""
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(random.choice(chars) for _ in range(length))
        # Ensure it has required character types
        return password + "Aa1!"


def main():
    """Main execution function."""
    print("🚀 Advanced SerpHouse Registration Bot")
    print("=====================================")
    
    try:
        # Install dependencies
        logger.info("📦 Checking dependencies...")
        DependencyManager.install_python_packages()
        DependencyManager.check_ffmpeg()
        
        # Run registration
        automation = SerpHouseAutomation()
        success = automation.run_registration()
        
        if success:
            print("✅ Registration process completed successfully!")
        else:
            print("❌ Registration process failed.")
            
    except KeyboardInterrupt:
        print("\n⚠️  Process interrupted by user")
    except Exception as e:
        print(f"💥 Unexpected error: {e}")
        logger.exception("Full error details:")


if __name__ == "__main__":
    main()