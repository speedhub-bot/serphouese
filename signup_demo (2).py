#!/usr/bin/env python3
"""
SerpHouse signup demo using disposable email (tempmailpro.io) + audio-bypass
reCAPTCHA solver based on sarperavci/GoogleRecaptchaBypass (DrissionPage).

Prereqs:
    pip install DrissionPage pydub SpeechRecognition requests
    # ffmpeg must be installed and on PATH (pydub needs it for mp3->wav)
    # e.g. apt install ffmpeg     /     brew install ffmpeg

Run:
    python signup_demo.py

By default DRY_RUN=True -> fills the form but does NOT click Register.
Set DRY_RUN=False to actually submit.
"""

import os, re, time, random, string, urllib.request
import pydub, speech_recognition
from DrissionPage import ChromiumPage, ChromiumOptions

DRY_RUN = True
SERPHOUSE_URL = "https://www.serphouse.com/register"
TEMPMAIL_URL  = "https://tempmailpro.io/"


# -------- RecaptchaSolver (audio bypass, adapted from sarperavci) ----------
class RecaptchaSolver:
    TEMP_DIR = "/tmp" if os.name != "nt" else os.getenv("TEMP")
    T_STD, T_SHORT, T_DET = 8, 1.5, 0.1

    def __init__(self, driver: ChromiumPage):
        self.driver = driver

    def solve(self):
        self.driver.wait.ele_displayed("@title=reCAPTCHA", timeout=self.T_STD)
        time.sleep(0.2)
        anchor = self.driver("@title=reCAPTCHA")
        anchor.wait.ele_displayed(".rc-anchor-content", timeout=self.T_STD)
        anchor(".rc-anchor-content", timeout=self.T_SHORT).click()
        time.sleep(1.0)
        if self.is_solved():
            return True

        challenge = self.driver("xpath://iframe[contains(@title, 'recaptcha')]")
        challenge.wait.ele_displayed("#recaptcha-audio-button", timeout=self.T_STD)
        challenge("#recaptcha-audio-button", timeout=self.T_SHORT).click()
        time.sleep(0.5)
        if self.is_detected():
            raise RuntimeError("reCAPTCHA: bot detected (audio button blocked)")

        challenge.wait.ele_displayed("#audio-source", timeout=self.T_STD)
        src = challenge("#audio-source").attrs["src"]
        text = self._audio_to_text(src)
        challenge("#audio-response").input(text.lower())
        challenge("#recaptcha-verify-button").click()
        time.sleep(1.0)
        return self.is_solved()

    def _audio_to_text(self, url: str) -> str:
        tag = random.randrange(1, 1_000_000)
        mp3 = os.path.join(self.TEMP_DIR, f"rc_{tag}.mp3")
        wav = os.path.join(self.TEMP_DIR, f"rc_{tag}.wav")
        try:
            urllib.request.urlretrieve(url, mp3)
            pydub.AudioSegment.from_mp3(mp3).export(wav, format="wav")
            r = speech_recognition.Recognizer()
            with speech_recognition.AudioFile(wav) as s:
                audio = r.record(s)
            return r.recognize_google(audio)
        finally:
            for p in (mp3, wav):
                try: os.remove(p)
                except OSError: pass

    def is_solved(self) -> bool:
        try:
            return "style" in self.driver.ele(
                ".recaptcha-checkbox-checkmark", timeout=self.T_SHORT
            ).attrs
        except Exception:
            return False

    def is_detected(self) -> bool:
        try:
            return self.driver.ele("Try again later", timeout=self.T_DET) \
                              .states().is_displayed
        except Exception:
            return False


# ----------------------------- helpers --------------------------------------
def rand_pw(n=14):
    pool = string.ascii_letters + string.digits + "!@#$%"
    return "".join(random.choices(pool, k=n)) + "Aa1!"


def grab_tempmail_address(tab) -> str:
    tab.get(TEMPMAIL_URL)
    tab.wait.ele_displayed("xpath://div[contains(text(),'@tempmailpro.io')]", timeout=20)
    el = tab.ele("xpath://div[contains(text(),'@tempmailpro.io')]")
    return el.text.strip()


def wait_for_verification_link(tab, timeout=180) -> str:
    """Poll tempmailpro inbox; open first new mail; extract verify URL."""
    pattern = re.compile(r"https?://\S*(?:verify|confirm|activate|signup)\S*", re.I)
    end = time.time() + timeout
    seen_msg = None
    while time.time() < end:
        # message buttons in the inbox list
        msgs = tab.eles("xpath://button[contains(@class,'font-mono')]")
        if msgs:
            msgs[0].click()
            time.sleep(2)
            body = tab.html
            m = pattern.search(body)
            if m:
                return m.group(0)
            # try iframe (some templates render body inside one)
            for f in tab.get_frames() if hasattr(tab, "get_frames") else []:
                m = pattern.search(f.html)
                if m:
                    return m.group(0)
        time.sleep(3)
    raise TimeoutError("Verification email never arrived")


def fill_serphouse(tab, email, password):
    tab.get(SERPHOUSE_URL)
    tab.wait.ele_displayed("#email", timeout=20)

    tab.ele("#name").input("Demo User")
    tab.ele("#email").input(email)
    tab.ele("#password").input(password)
    tab.ele("#password-confirm").input(password)

    # Best-effort optional fields (skip silently if absent)
    for sel, val in [
        ("#full_name", "Demo User"),
        ("#address1", "1 Test Way"),
        ("#city",     "Testville"),
        ("#zip",      "00000"),
        ("#phone",    "+15555550100"),
    ]:
        try:
            e = tab.ele(sel, timeout=1)
            if e: e.input(val)
        except Exception:
            pass

    # Tick ToS if present
    try:
        tab.ele("#terms-of-service", timeout=1).click()
    except Exception:
        pass

    # IMPORTANT: leave honeypots empty
    #   sh_6HwWAnGzW9RDjGBF  (randomized)
    #   valid_from           (timing trap)


# ------------------------------- main ---------------------------------------
def main():
    opts = ChromiumOptions()
    opts.set_argument("--lang=en-US")
    driver = ChromiumPage(opts)

    mail_tab = driver
    email = grab_tempmail_address(mail_tab)
    print(f"[+] disposable email: {email}")

    sh_tab = driver.new_tab(SERPHOUSE_URL)
    password = rand_pw()
    fill_serphouse(sh_tab, email, password)
    print("[+] form filled")

    print("[+] solving reCAPTCHA via audio bypass ...")
    solver = RecaptchaSolver(sh_tab)
    if not solver.solve():
        raise SystemExit("reCAPTCHA solve failed")
    print("[+] reCAPTCHA solved")

    if DRY_RUN:
        print("[DRY_RUN] stopping before submit. Set DRY_RUN=False to register.")
        print(f"    email:    {email}")
        print(f"    password: {password}")
        input("Press Enter to close browser...")
        return

    sh_tab.ele("button[type=submit]").click()
    print("[+] submitted; waiting for verification mail ...")
    mail_tab.set.activate()
    link = wait_for_verification_link(mail_tab)
    print(f"[+] verify link: {link}")
    verify_tab = driver.new_tab(link)
    verify_tab.wait.load_start()
    time.sleep(3)
    print("[+] verification opened. Done.")
    print(f"    email:    {email}")
    print(f"    password: {password}")


if __name__ == "__main__":
    main()
