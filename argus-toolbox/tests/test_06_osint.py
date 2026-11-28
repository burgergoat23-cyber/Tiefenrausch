from conftest import lauf

HEADER = """Delivered-To: ich@gmail.com
Received: by 2002:a05:6000:1::1 with SMTP id x; Fri, 27 Nov 2026 10:00:03 -0800
Received: from mail.paypa1-sicherheit.ru (mail.paypa1-sicherheit.ru [185.12.34.56])
        by mx.google.com with ESMTPS id abc; Fri, 27 Nov 2026 10:00:02 -0800
Received-SPF: fail (google.com: domain of info@paypa1-sicherheit.ru does not designate 185.12.34.56)
Authentication-Results: mx.google.com; dkim=none; spf=fail smtp.mailfrom=paypa1-sicherheit.ru; dmarc=fail (p=REJECT) header.from=paypal.com
Return-Path: <info@paypa1-sicherheit.ru>
From: "PayPal Service" <service@paypal.com>
Reply-To: hilfe@gmx-konto.example
To: ich@gmail.com
Subject: Ihr Konto wurde eingeschränkt
Date: Fri, 27 Nov 2026 19:00:00 +0100
"""


def test_email_recon(fake_dns):
    fake_dns[("gmail.com", "MX")] = ["5 gmail-smtp-in.l.google.com.", "10 alt1.gmail-smtp-in.l.google.com."]
    fake_dns[("mailinator.com", "MX")] = ["10 mail.mailinator.com."]
    t = lauf("EmailRecon", email="max.muster@gmail.com").text
    assert "Format       gültig" in t and "Google" in t and "2 MX-Einträge" in t
    assert "JA ⚠" in lauf("EmailRecon", email="test@mailinator.com").text
    assert "existiert nicht" in lauf("EmailRecon", email="a@gibtsnicht-xyz.de").text
    assert "ungültig" in lauf("EmailRecon", email="kein at zeichen").warnung


def test_github_repo(fake_http):
    fake_http["https://api.github.com/repos/python/cpython"] = (200, {
        "full_name": "python/cpython", "description": "The Python programming language",
        "stargazers_count": 65000, "forks_count": 31000, "open_issues_count": 9000, "language": "Python",
        "license": {"spdx_id": "Python-2.0"}, "default_branch": "main", "created_at": "2017-02-10T19:23:51Z",
        "pushed_at": "2026-11-27T10:00:00Z", "html_url": "https://github.com/python/cpython"})
    t = lauf("GithubRepo", repo="https://github.com/python/cpython.git").text
    assert "Sterne       65.000" in t and "Sprache      Python" in t and "Letzter Push 2026-11-27" in t
    assert lauf("GithubRepo", repo="nur-ein-teil").warnung


def test_github_repo_limit(fake_http):
    fake_http["https://api.github.com/repos/a/b"] = (403, {"message": "rate limit"})
    assert "Limit" in lauf("GithubRepo", repo="a/b").warnung


def test_github_profil(fake_http):
    fake_http["https://api.github.com/users/torvalds"] = (200, {
        "login": "torvalds", "type": "User", "name": "Linus Torvalds", "location": "Portland, OR",
        "public_repos": 8, "followers": 250000, "following": 0, "created_at": "2011-09-03T15:26:22Z",
        "html_url": "https://github.com/torvalds"})
    fake_http["https://api.github.com/users/niemand"] = (404, {"message": "Not Found"})
    t = lauf("GithubProfil", name="@torvalds").text
    assert "Linus Torvalds" in t and "Follower     250000" in t and "Seit         2011-09-03" in t
    assert "gibt es nicht" in lauf("GithubProfil", name="niemand").warnung


def test_username_search(fake_http):
    n = "argustester"
    fake_http[f"https://api.github.com/users/{n}"] = (200, {})
    fake_http[f"https://www.reddit.com/user/{n}/about.json"] = (404, {})
    fake_http[f"https://passport.twitch.tv/usernames/{n}"] = (204, "")
    fake_http[f"https://www.youtube.com/@{n}"] = (200, "<html>")
    fake_http["https://users.roblox.com/v1/usernames/users"] = (200, {"data": [{"id": 123, "name": n}]})
    fake_http[f"https://steamcommunity.com/id/{n}"] = (200, "<div class='error_ctn'>The specified profile could not be found.</div>")
    t = lauf("UsernameSearch", name=n).text
    assert "auf 3 von 6 Plattformen" in t
    assert "Roblox    existiert ✔" in t and "users/123/profile" in t
    assert "Steam     existiert nicht" in t and "Twitch    existiert nicht" in t
    assert lauf("UsernameSearch", name="böser name!").warnung


def test_username_search_ohne_internet(fake_http):
    t = lauf("UsernameSearch", name="irgendwer").text
    assert "auf 0 von 6" in t and t.count("unklar") == 6


def test_phone_recon():
    t = lauf("PhoneRecon", nummer="0151 23456789", land="DE").text
    assert "Gültig       ja" in t and "E.164        +4915123456789" in t
    assert "Typ          Handy" in t and "Land         Deutschland (DE)" in t
    assert "T-Mobile" in t
    fest = lauf("PhoneRecon", nummer="+49 30 1234567").text
    assert "Festnetz" in fest and "Berlin" in fest
    assert lauf("PhoneRecon", nummer="hallo").warnung


def test_email_headers():
    t = lauf("EmailHeaders", header=HEADER).text
    assert "2 Stationen" in t and "185.12.34.56" in t
    assert "SPF    ✖ fail" in t and "DMARC  ✖ fail" in t
    assert "Return-Path (paypa1-sicherheit.ru) passt nicht" in t
    assert "andere Domain (gmx-konto.example)" in t
    assert lauf("EmailHeaders", header="einfach nur text ohne doppelpunkt").warnung
