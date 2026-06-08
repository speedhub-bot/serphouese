#!/usr/bin/env python3
"""
Configuration file for the advanced CAPTCHA bypass system.
Centralized settings for proxies, user agents, and behavior parameters.
"""

import random
import string
from typing import List, Dict

# Main configuration
CONFIG = {
    "dry_run": True,  # Set to False to actually submit forms
    "max_retries": 3,
    "proxy_timeout": 30,
    "captcha_timeout": 60,
    "page_load_timeout": 30,
}

# URLs
URLS = {
    "serphouse_register": "https://www.serphouse.com/register",
    "tempmail": "https://tempmailpro.io/",
    "alternative_tempmail": [
        "https://10minutemail.com/",
        "https://temp-mail.org/",
        "https://guerrillamail.com/"
    ]
}

# Extended proxy list with multiple providers and formats
RESIDENTIAL_PROXIES = [
    # iProyal (your original)
    "geo.iproyal.com:12321:eunC8pGYtdXnVQsA:WykMYfKrD7dOStCh_country-sk",
    "geo.iproyal.com:12321:3KczVJRPx3Q3Eynw:B5VXNP6vnulAFqGF_country-us_city-irvine",
    
    # Decodo (your original)
    "gate.decodo.com:7000:user-sp9az8usep-country-us-city-los_angeles-session-1-sessionduration-60:kwUMed36iFlT1r~5bv",
    
    # German proxies (your original)
    "proxy1.z.hspv.nrw.de:8888:s070326:MarciePfote4!",
    "proxy1.z.hspv.nrw.de:8888:s074938:Avs1avs!",
    
    # Additional format examples (add your real proxies here)
    # Format: host:port:username:password
    
    # Oxylabs format examples
    # "pr.oxylabs.io:10000:customer-username:password",
    # "pr.oxylabs.io:10001:customer-username-cc-us:password",
    
    # Smartproxy format examples  
    # "gate.smartproxy.com:10000:spuser123:password123",
    # "us.smartproxy.com:20000:user-country-us-session-rand123:pass",
    
    # ProxyRack format examples
    # "premium-residential.proxyrack.net:333:username:password",
    # "rotating-residential.proxyrack.net:222:user-session-rand456:pass",
    
    # NetNut format examples
    # "gw.ntnt.io:5959:username-country-us:password",
    # "gw-us.ntnt.io:5959:user-session-sticky789:pass",
    
    # GeoSurf format examples
    # "premium-datacenter.geosurf.com:8000:geosurf-username:password",
    # "premium-residential.geosurf.com:9000:user-country-gb-city-london:pass",
]

# User agent rotation
USER_AGENTS = [
    # Windows Chrome
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    
    # Windows Firefox
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:119.0) Gecko/20100101 Firefox/119.0",
    
    # Windows Edge
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
    
    # macOS Chrome
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    
    # macOS Safari
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
    
    # Linux Chrome
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

# Browser stealth options
STEALTH_OPTIONS = [
    "--disable-blink-features=AutomationControlled",
    "--disable-web-security",
    "--disable-features=VizDisplayCompositor", 
    "--disable-extensions",
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-gpu",
    "--disable-plugins-discovery",
    "--disable-preconnect",
    "--disable-sync",
    "--disable-translate",
    "--hide-scrollbars",
    "--mute-audio",
    "--no-first-run",
    "--disable-background-networking",
    "--disable-background-timer-throttling",
    "--disable-client-side-phishing-detection",
    "--disable-default-apps",
    "--disable-hang-monitor",
    "--disable-popup-blocking",
    "--disable-prompt-on-repost",
    "--disable-domain-reliability",
    "--disable-component-update",
]

# Timing configurations (human-like delays)
TIMING = {
    "page_load": (2, 4),           # Wait after page loads
    "before_captcha": (1, 3),      # Before interacting with CAPTCHA
    "after_click": (0.5, 2),       # After clicking elements
    "typing_delay": (0.05, 0.15),  # Between keystrokes
    "form_field": (0.2, 0.8),      # Between form fields
    "retry_delay": (3, 8),         # Between retry attempts
}

# Form data generators
def generate_realistic_names():
    """Generate realistic name combinations."""
    first_names = [
        'Alex', 'Jordan', 'Casey', 'Taylor', 'Morgan', 'Riley', 'Avery', 'Quinn',
        'Blake', 'Cameron', 'Drew', 'Emery', 'Finley', 'Harper', 'Hayden', 'Jesse',
        'Kai', 'Logan', 'Marley', 'Parker', 'Peyton', 'Reese', 'River', 'Sage',
        'Skylar', 'Sydney', 'Tatum', 'Teagan', 'Tess', 'Zion'
    ]
    
    last_names = [
        'Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis',
        'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson',
        'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin', 'Lee', 'Perez', 'Thompson',
        'White', 'Harris', 'Sanchez', 'Clark', 'Ramirez', 'Lewis', 'Robinson'
    ]
    
    return random.choice(first_names), random.choice(last_names)

def generate_address():
    """Generate realistic address data."""
    street_numbers = range(100, 9999)
    street_names = [
        'Oak', 'Pine', 'Maple', 'Cedar', 'Elm', 'Main', 'Park', 'Washington',
        'Lincoln', 'Jefferson', 'Madison', 'Jackson', 'Franklin', 'Church', 'School',
        'State', 'Center', 'Union', 'Liberty', 'College', 'Forest', 'Garden'
    ]
    
    street_types = ['St', 'Ave', 'Rd', 'Dr', 'Ln', 'Ct', 'Blvd', 'Way', 'Pl']
    
    cities = [
        'Springfield', 'Madison', 'Franklin', 'Georgetown', 'Arlington', 'Fairview',
        'Bristol', 'Clinton', 'Riverside', 'Auburn', 'Salem', 'Troy', 'Oxford',
        'Richmond', 'Newport', 'Kingston', 'Ashland', 'Burlington', 'Manchester',
        'Dover', 'Hudson', 'Lebanon', 'Concord', 'Milford', 'Chester'
    ]
    
    return {
        'address': f"{random.choice(street_numbers)} {random.choice(street_names)} {random.choice(street_types)}",
        'city': random.choice(cities),
        'zip': f"{random.randint(10000, 99999)}",
        'phone': f"+1{random.randint(200, 999)}{random.randint(1000000, 9999999)}"
    }

def generate_password(length: int = 16) -> str:
    """Generate a secure password."""
    # Ensure password has all required character types
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    password = ''.join(random.choice(chars) for _ in range(length - 4))
    
    # Add required characters
    password += random.choice(string.ascii_uppercase)  # Uppercase
    password += random.choice(string.ascii_lowercase)  # Lowercase  
    password += random.choice(string.digits)          # Number
    password += random.choice("!@#$%^&*")            # Special
    
    # Shuffle the password
    password_list = list(password)
    random.shuffle(password_list)
    return ''.join(password_list)

# Audio processing configuration
AUDIO_CONFIG = {
    "temp_dir": None,  # Will be set to appropriate temp dir for OS
    "recognition_services": [
        "google",      # Primary: Google Speech Recognition
        "sphinx",      # Fallback: CMU Sphinx (offline)
        "wit",         # Alternative: Wit.ai (requires API key)
    ],
    "audio_processing": {
        "normalize": True,
        "noise_reduction": True, 
        "speed_adjustment": False,
    }
}

# CAPTCHA solving configuration
CAPTCHA_CONFIG = {
    "max_audio_attempts": 3,
    "audio_timeout": 30,
    "recognition_timeout": 10,
    "iframe_wait_timeout": 15,
    "challenge_types": ["audio"],  # Focus on audio challenges
    "fallback_strategies": [
        "refresh_and_retry",
        "different_proxy",
        "new_browser_session"
    ]
}

# Logging configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "captcha_bypass.log",
    "max_size_mb": 10,
    "backup_count": 5
}

# Export main configuration
__all__ = [
    'CONFIG', 'URLS', 'RESIDENTIAL_PROXIES', 'USER_AGENTS', 'STEALTH_OPTIONS',
    'TIMING', 'AUDIO_CONFIG', 'CAPTCHA_CONFIG', 'LOGGING_CONFIG',
    'generate_realistic_names', 'generate_address', 'generate_password'
]