"""Login sederhana untuk ORBIT.

Akun disimpan di .streamlit/secrets.toml (password berupa hash, bukan teks biasa):

    [users]
    admin = "<hasil dari: python auth.py>"

Membuat hash password:   python auth.py
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import sys
import time

import streamlit as st

ITERATIONS = 200_000
MAX_ATTEMPTS = 5      # salah password berturut-turut
LOCK_SECONDS = 30     # lama pemblokiran sementara


# =========================================================
# PASSWORD HASHING
# =========================================================

def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), ITERATIONS
    ).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, digest = stored.split("$", 1)
        candidate = hash_password(password, salt).split("$", 1)[1]
    except (ValueError, AttributeError):
        return False
    return hmac.compare_digest(candidate, digest)


_DUMMY_HASH = hash_password("dummy-password")


def load_users() -> dict:
    try:
        return dict(st.secrets["users"])
    except (KeyError, FileNotFoundError):
        return {}


def check_login(username: str, password: str) -> bool:
    users = load_users()
    stored = users.get(username)
    if stored is None:
        verify_password(password, _DUMMY_HASH)   # waktu respons tetap serupa
        return False
    return verify_password(password, str(stored))


# =========================================================
# UI
# =========================================================

LOGIN_CSS = """
<style>
[data-testid="stSidebar"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"] { display: none; }
.block-container { max-width: 480px; padding-top: 5rem; }
.login-title { text-align: center; font-size: 2.2rem; font-weight: 800; letter-spacing: 0.08em; margin: 0; }
.login-sub { text-align: center; opacity: 0.7; margin: 4px 0 24px 0; }
</style>
"""


def show_login() -> None:
    """Tampilkan form login. Panggil st.stop() setelahnya di file utama."""
    st.markdown(LOGIN_CSS, unsafe_allow_html=True)
    st.markdown('<p class="login-title">🛰️ ORBIT</p>', unsafe_allow_html=True)
    st.markdown('<p class="login-sub">Silakan masuk untuk melanjutkan</p>', unsafe_allow_html=True)

    if not load_users():
        st.error(
            "Belum ada akun. Tambahkan bagian [users] di .streamlit/secrets.toml "
            "(buat hash password dengan menjalankan: python auth.py)."
        )
        return

    locked_until = st.session_state.get("login_locked_until", 0)
    remaining = int(locked_until - time.time())
    locked = remaining > 0

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button(
            "Masuk", type="primary", width="stretch", disabled=locked
        )

    if locked:
        st.warning(f"Terlalu banyak percobaan. Coba lagi dalam {remaining} detik.")

    if submitted and not locked:
        if check_login(username.strip(), password):
            st.session_state.authenticated = True
            st.session_state.username = username.strip()
            st.session_state.login_attempts = 0
            st.rerun()
        else:
            attempts = st.session_state.get("login_attempts", 0) + 1
            st.session_state.login_attempts = attempts
            if attempts >= MAX_ATTEMPTS:
                st.session_state.login_locked_until = time.time() + LOCK_SECONDS
                st.session_state.login_attempts = 0
                st.error(f"Terlalu banyak percobaan. Diblokir {LOCK_SECONDS} detik.")
            else:
                st.error(
                    f"Username atau password salah "
                    f"(percobaan {attempts}/{MAX_ATTEMPTS})."
                )

    if st.button("← Kembali ke Beranda", width="stretch"):
        st.session_state.started = False
        st.rerun()


def logout() -> None:
    st.session_state.authenticated = False
    st.session_state.username = None
    st.session_state.messages = []      # hapus riwayat chat milik sesi sebelumnya


# =========================================================
# CLI: python auth.py  -> membuat baris untuk secrets.toml
# =========================================================

if __name__ == "__main__":
    import getpass

    name = input("Username : ").strip()
    pw = getpass.getpass("Password : ")
    if not name or not pw:
        sys.exit("Username dan password tidak boleh kosong.")
    print("\nSalin baris berikut ke bagian [users] di .streamlit/secrets.toml:\n")
    print(f'{name} = "{hash_password(pw)}"')