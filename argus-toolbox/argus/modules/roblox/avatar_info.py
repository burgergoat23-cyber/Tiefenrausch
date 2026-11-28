from collections import defaultdict

from argus.modules.roblox._api import RobloxTool, hole


class AvatarInfo(RobloxTool):
    name = "Avatar Info"
    beschreibung = "Getragene Items und Avatar-Bild-Link"
    nr = 9

    def run(self, e):
        uid, u = self.kopf(e)
        a = hole(f"https://avatar.roblox.com/v1/users/{uid}/avatar")
        bild = hole(f"https://thumbnails.roblox.com/v1/users/avatar?userIds={uid}&size=420x420&format=Png&isCircular=false")
        url = ((bild.get("data") or [{}])[0]).get("imageUrl") or "–"
        nach_art = defaultdict(list)
        for item in a.get("assets") or []:
            nach_art[(item.get("assetType") or {}).get("name", "Sonstiges")].append(item)
        zeilen = [f"{u.get('name')} (ID {uid})", f"Avatar-Typ   {a.get('playerAvatarType', '?')}",
                  f"Bild         {url}", "", f"GETRAGEN ({sum(len(v) for v in nach_art.values())} Items)"]
        for art in sorted(nach_art):
            for item in nach_art[art]:
                zeilen.append(f"  {art:<16} {item.get('name')}  ·  https://www.roblox.com/catalog/{item.get('id')}")
        if a.get("emotes"):
            zeilen.append(f"\nEmotes: {', '.join(x.get('assetName', '?') for x in a['emotes'])}")
        return "\n".join(zeilen)
