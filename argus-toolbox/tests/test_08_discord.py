from conftest import lauf

INVITE = {"code": "python", "expires_at": None,
          "guild": {"id": "267624335836053506", "name": "Python", "description": "Die größte Python-Community",
                    "verification_level": 3, "vanity_url_code": "python", "features": ["VERIFIED", "COMMUNITY"],
                    "nsfw_level": 0},
          "channel": {"id": "1", "name": "welcome"},
          "approximate_member_count": 412345, "approximate_presence_count": 51234}


def test_invite_info(fake_http):
    fake_http["https://discord.com/api/v10/invites/python"] = (200, INVITE)
    t = lauf("InviteInfo", link="https://discord.gg/python").text
    assert "Server       Python" in t and "Mitglieder   412.345" in t and "Online       51.234" in t
    assert "Kanal        #welcome" in t and "Verified" in t and "Läuft ab     nie" in t
    assert "?with_counts=true" in str(fake_http["_anfragen"][1][0].url)
    fake_http["https://discord.com/api/v10/invites/weg"] = (404, {"message": "Unknown Invite"})
    assert "ungültig oder abgelaufen" in lauf("InviteInfo", link="discord.com/invite/weg").warnung
    assert lauf("InviteInfo", link="kein link!").warnung


def test_snowflake():
    t = lauf("SnowflakeDecode", id="175928847299117063").text
    # Beispiel aus der offiziellen Discord-Dokumentation
    assert "Erstellt     30.04.2016 11:18:25 UTC" in t and "Unix (ms)    1462015105796" in t
    assert "Worker       1" in t and "Prozess      0" in t and "Zähler       7" in t
    assert lauf("SnowflakeDecode", id="123").warnung
