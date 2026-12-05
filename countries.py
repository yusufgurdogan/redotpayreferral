"""Country names for the availability checker, and how RedotPay's help center spells them."""
import re
import unicodedata

COUNTRIES = """Afghanistan|Albania|Algeria|Andorra|Angola|Antigua and Barbuda|Argentina|Armenia|Australia|Austria|Azerbaijan|
Bahamas|Bahrain|Bangladesh|Barbados|Belarus|Belgium|Belize|Benin|Bhutan|Bolivia|Bosnia and Herzegovina|Botswana|Brazil|Brunei|
Bulgaria|Burkina Faso|Burundi|Cambodia|Cameroon|Canada|Cape Verde|Central African Republic|Chad|Chile|China|Colombia|Comoros|
Republic of the Congo|DR Congo|Costa Rica|Côte d'Ivoire|Croatia|Cuba|Cyprus|Czechia|Denmark|Djibouti|Dominica|Dominican Republic|
Ecuador|Egypt|El Salvador|Equatorial Guinea|Eritrea|Estonia|Eswatini|Ethiopia|Fiji|Finland|France|Gabon|Gambia|Georgia|Germany|
Ghana|Greece|Grenada|Guatemala|Guinea|Guinea-Bissau|Guyana|Haiti|Honduras|Hong Kong|Hungary|Iceland|India|Indonesia|Iran|Iraq|
Ireland|Israel|Italy|Jamaica|Japan|Jordan|Kazakhstan|Kenya|Kiribati|Kosovo|Kuwait|Kyrgyzstan|Laos|Latvia|Lebanon|Lesotho|Liberia|
Libya|Liechtenstein|Lithuania|Luxembourg|Macau|Madagascar|Malawi|Malaysia|Maldives|Mali|Malta|Marshall Islands|Mauritania|
Mauritius|Mexico|Micronesia|Moldova|Monaco|Mongolia|Montenegro|Morocco|Mozambique|Myanmar|Namibia|Nauru|Nepal|Netherlands|
New Zealand|Nicaragua|Niger|Nigeria|North Korea|North Macedonia|Norway|Oman|Pakistan|Palau|Palestine|Panama|Papua New Guinea|
Paraguay|Peru|Philippines|Poland|Portugal|Qatar|Romania|Russia|Rwanda|Saint Kitts and Nevis|Saint Lucia|
Saint Vincent and the Grenadines|Samoa|San Marino|São Tomé and Príncipe|Saudi Arabia|Senegal|Serbia|Seychelles|Sierra Leone|
Singapore|Slovakia|Slovenia|Solomon Islands|Somalia|South Africa|South Korea|South Sudan|Spain|Sri Lanka|Sudan|Suriname|Sweden|
Switzerland|Syria|Taiwan|Tajikistan|Tanzania|Thailand|Timor-Leste|Togo|Tonga|Trinidad and Tobago|Tunisia|Turkey|Turkmenistan|
Tuvalu|Uganda|Ukraine|United Arab Emirates|United Kingdom|United States|Uruguay|Uzbekistan|Vanuatu|Vatican City|Venezuela|
Vietnam|Yemen|Zambia|Zimbabwe"""
COUNTRIES = [c.strip() for c in COUNTRIES.replace("\n", "").split("|")]

# Our name -> the name RedotPay uses in its lists (only where they differ).
REDOTPAY_NAME = {"China": "Mainland China", "DR Congo": "Congo (Democratic Republic of the)"}

# Extra spellings people type into the checker.
ALIASES = {"usa": "United States", "us": "United States", "america": "United States", "uk": "United Kingdom",
           "great britain": "United Kingdom", "britain": "United Kingdom", "england": "United Kingdom",
           "turkiye": "Turkey", "uae": "United Arab Emirates", "dubai": "United Arab Emirates", "korea": "South Korea",
           "czech republic": "Czechia", "holland": "Netherlands", "ivory coast": "Côte d'Ivoire", "burma": "Myanmar",
           "drc": "DR Congo", "mainland china": "China", "prc": "China", "macao": "Macau", "vatican": "Vatican City",
           "east timor": "Timor-Leste", "swaziland": "Eswatini", "cabo verde": "Cape Verde"}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def slug(name):
    return norm(name).replace(" ", "-")


def rp_key(name):
    """Key for matching our country name against an entry in one of RedotPay's lists."""
    return norm(REDOTPAY_NAME.get(name, name))
