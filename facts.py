"""Read the facts the site relies on from RedotPay's public help center.

- The four country lists are parsed and used directly, so the country pages stay current.
- Other articles (fees, referral rules, card rules) are fingerprinted. When one changes, the build
  reports it so the copy on the site can be checked by a person.
"""
import datetime as dt
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request

BASE = "https://helpcenter.redotpay.com/en/articles/"
UA = "Mozilla/5.0 (compatible; redotpayreferral-site-builder/1.0)"

LISTS = {
    "citizenship": "10339263-unsupported-countries-regions",
    "location": "14252906-location-based-access-restrictions",
    "issuance": "14254838-card-issuance-restrictions",
    "delivery": "14255319-card-delivery-restrictions",
}

# Articles whose content the site's text is based on.
WATCHED = {
    "fees": "10339271-redotpay-card-fees-limits",
    "merchant_fee": "10339275-which-purchases-have-a-transaction-fee",
    "atm": "10622095-can-i-withdraw-cash-from-an-atm-and-are-there-any-fees",
    "issuance_fee": "10566200-are-there-any-fees-for-getting-a-card",
    "welcome_reward": "10339297-how-do-i-use-my-5-usds-sign-up-reward",
    "referral_rules": "10339296-how-to-invite-friends-and-earn-rewards",
    "referral_code": "10521800-how-do-i-use-a-referral-code",
    "kyc": "10920717-identity-verification-requirements",
    "verify": "10339261-how-to-verify-your-identity",
    "virtual_card": "10721182-how-do-i-get-a-virtual-card",
    "physical_card": "10721338-how-do-i-get-a-physical-card",
    "delivery_time": "10566192-how-long-does-card-delivery-take",
    "card_count": "10566203-how-many-redotpay-cards-can-i-have",
    "card_validity": "10566219-how-long-is-my-redotpay-card-valid-for",
    "no_monthly_fee": "10566233-are-there-any-fees-if-i-don-t-use-my-redotpay-card-for-a-month",
    "replace_virtual": "10339267-how-to-replace-your-virtual-card",
    "services": "11070044-redotpay-services-and-features",
    "kyt": "10339287-what-is-know-your-transaction-kyt",
    "japan": "17634849-notice-to-redotpay-users-in-japan",
}


def url(key):
    return BASE + {**LISTS, **WATCHED}[key]


def _fetch(path):
    for attempt in range(4):
        try:
            req = urllib.request.Request(BASE + path, headers={"User-Agent": UA, "Accept-Language": "en"})
            with urllib.request.urlopen(req, timeout=40) as r:
                page = r.read().decode("utf-8", "replace")
            m = re.search(r"<article[^>]*>(.*?)</article>", page, re.S)
            if not m:
                raise ValueError("no article body")
            return m.group(1)
        except (urllib.error.URLError, TimeoutError, ValueError) as ex:
            if attempt == 3:
                raise RuntimeError(f"{path}: {ex}") from None
            time.sleep(3 * (attempt + 1))


def _text(body):
    body = body.split("Related Articles")[0]
    body = re.sub(r"<img[^>]*src=\"([^\"?]+)[^\"]*\"[^>]*>", r" [image \1] ", body)  # signed URLs change; the file name doesn't
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", html.unescape(body)).strip()


def _countries(body):
    cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", body, re.S)]
    return [c for c in cells if c and len(c) < 80]


def fetch(prev=None):
    """-> (facts dict, list of changed watched keys). Raises if the help center can't be read."""
    prev = prev or {}
    lists, hashes = {}, {}
    for key, path in LISTS.items():
        body = _fetch(path)
        lists[key] = _countries(body)
        if len(lists[key]) < 10:
            raise RuntimeError(f"{key} list looks wrong ({len(lists[key])} entries)")
        time.sleep(0.4)
    for key, path in WATCHED.items():
        hashes[key] = hashlib.sha256(_text(_fetch(path)).encode()).hexdigest()[:16]
        time.sleep(0.4)
    old = prev.get("hashes", {})
    changed = [k for k, h in hashes.items() if k in old and old[k] != h]
    changed += [f"list:{k}" for k in lists if prev.get("lists", {}).get(k) not in (None, lists[k])]
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"help center: {sum(map(len, lists.values()))} list entries, {len(hashes)} articles checked, "
          f"{len(changed)} changed", file=sys.stderr)
    return {"checked_at": now, "lists": lists, "hashes": hashes}, changed


if __name__ == "__main__":
    f, ch = fetch()
    print(json.dumps({k: len(v) for k, v in f["lists"].items()}), ch)
