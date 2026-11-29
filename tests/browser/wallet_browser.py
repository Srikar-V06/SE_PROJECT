"""Live UI contract, invoked explicitly by the browser CI job."""
import os
import secrets

import pytest
from playwright.sync_api import expect, sync_playwright

from app import cli


@pytest.mark.parametrize("width", [1280, 360])
def test_wallet_journey(live_api, monkeypatch, width):
    wallet_email = "recipient@example.org"
    wallet_password = secrets.token_urlsafe(24)
    admin_email = "admin@example.org"
    admin_password = secrets.token_urlsafe(24)
    monkeypatch.setattr(cli, "getpass", lambda _prompt: admin_password)
    cli.main(["create-admin", "--email", admin_email, "--name", "Browser admin"])

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv("BROWSER_CHANNEL"))
        page = browser.new_page(viewport={"width": width, "height": 850})
        with page.expect_response(lambda response: "/operations.js?" in response.url) as module:
            document = page.goto(live_api + "#admin-panel")
        assert document.headers["cache-control"] == "no-cache"
        assert module.value.headers["cache-control"] == "no-cache"
        nav = page.get_by_role("navigation", name="Workspace", exact=True)
        heading = page.locator("#page-title")

        def open_page(name):
            link = nav.get_by_role("link", name=name, exact=True)
            link.click()
            expect(heading).to_have_text(name)
            expect(link).to_have_attribute("aria-current", "page")
            expect(page.locator("[data-page]:visible")).to_have_count(1)

        def sign_in(email, password):
            page.fill("#login-email", email)
            page.fill("#login-password", password)
            page.click("#login-form button")

        def create_wallet():
            open_page("Wallets")
            page.click("#wallet-form button")
            wallet = page.locator("#sender option[value]:not([value=''])")
            expect(wallet).to_have_count(1)
            return wallet.get_attribute("value")

        expect(page.get_by_role("heading", name="Admin sign-in")).to_be_visible()
        expect(page.locator("#show-register")).to_be_hidden()
        page.click("#show-user-login")
        page.click("#show-register")
        page.fill("#register-name", "Browser user")
        page.fill("#register-email", wallet_email)
        page.fill("#register-password", wallet_password)
        page.click("#register-form button")
        expect(page.locator("#login-email")).to_have_value(wallet_email)

        page.click("#show-admin-login")
        with page.expect_response(
            lambda response: response.url.endswith("/auth/logout") and response.status == 200
        ):
            sign_in(wallet_email, wallet_password)
        expect(page.locator("#status-message")).to_have_text("Sign in with an administrator account.")
        expect(page.locator("#dashboard-view")).to_be_hidden()
        page.click("#show-user-login")
        sign_in(wallet_email, wallet_password)
        expect(heading).to_have_text("Overview")
        expect(page.locator("#admin-nav")).to_be_hidden()
        dest = create_wallet()
        expect(page.locator("#admin-panel")).to_be_hidden()
        page.evaluate("window.location.hash = 'admin-panel'")
        expect(page).to_have_url(live_api + "#dashboard-home")
        expect(heading).to_have_text("Overview")
        expect(page.locator("#overview-balances")).to_contain_text("INR 0.00")
        open_page("Activity")
        page.go_back()
        expect(heading).to_have_text("Overview")
        page.go_forward()
        expect(heading).to_have_text("Activity")
        page.click("#logout-button")
        page.click("#show-admin-login")
        sign_in(admin_email, admin_password)
        expect(heading).to_have_text("Admin")
        expect(page.locator("#admin-panel")).to_be_visible()
        with page.expect_response(
            lambda response: "/ledger-entries?" in response.url and "wallet_id=" not in response.url
        ) as ledger:
            page.get_by_role("button", name="View ledger entries").press("Enter")
        assert ledger.value.status == 200
        expect(page).to_have_url(live_api + "#admin-panel")
        expect(page.locator("#admin-ledger-status")).to_have_text("No ledger entries yet.")
        source = create_wallet()
        open_page("Admin")
        page.fill("#fund-wallet", source)
        page.fill("#fund-amount", "10.00")
        page.click("#fund-form button")
        expect(page.locator("#receipt")).to_contain_text("FUNDING")
        page.click("#load-admin-ledger")
        expect(page.locator("#admin-ledger-list article")).to_have_count(2)

        attempts = []

        def lose_first_response(route):
            attempts.append((route.request.headers["idempotency-key"], route.request.post_data))
            response = route.fetch()
            assert response.status == 201
            if len(attempts) == 1:
                assert page.locator("#transfer-form button").is_disabled()
                page.locator("#transfer-form").evaluate("(form) => form.requestSubmit()")
                route.abort()
            else:
                assert response.headers.get("idempotent-replayed") == "true"
                route.fulfill(response=response)

        page.route("**/transfers", lose_first_response)
        open_page("Transfer")
        expect(page.locator("#receipt")).to_be_hidden()
        page.fill("#recipient", dest)
        page.fill("#transfer-amount", "2.50")
        page.click("#transfer-form button")
        page.get_by_role("button", name="Retry same request").click()
        expect(page.locator("#receipt")).to_contain_text("TRANSFER")
        assert len(attempts) == 2 and attempts[0] == attempts[1]
        tx = page.locator("#receipt-details p").first.inner_text().split(" · ")[1]
        open_page("Activity")
        page.click("#history-form button")
        page.get_by_role("button", name=f"View transaction {tx}").click()
        expect(page.locator("#history-section #receipt")).to_contain_text(tx)
        open_page("Admin")
        page.fill("#lookup-wallet", dest)
        page.get_by_role("button", name="Look up wallet").click()
        expect(page.locator("#admin-wallet-result")).to_contain_text("INR 2.50")
        page.fill("#lookup-transaction", tx)
        page.get_by_role("button", name="Look up transaction").click()
        expect(page.locator("#admin-panel #receipt")).to_contain_text(tx)
        page.fill("#reverse-id", tx)
        page.click("#reverse-form button")
        expect(page.locator("#receipt")).to_contain_text("Reversal of " + tx)
        page.click("#reconcile")
        expect(page.locator("#report")).to_contain_text("PASS")
        expect(page.locator("#report")).to_contain_text("3 transactions, 2 wallets and 6 entries")
        page.click("#load-admin-ledger")
        expect(page.locator("#admin-ledger-list article")).to_have_count(6)
        expect(page.locator("#admin-ledger-status")).to_have_text("Page 1 · Entries 1–6")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.click("#logout-button")
        expect(page.locator("#login-form")).to_be_visible()
        expect(page.locator("#dashboard-view")).to_be_hidden()
        browser.close()
