"""Swedish regions (län) and municipalities (kommuner) data."""

from typing import List, Optional

# Swedish counties (län) and their municipalities (kommuner)
# Source: Official Swedish administrative divisions
SWEDISH_REGIONS = {
    "Stockholm": [
        "Stockholm", "Huddinge", "Järfälla", "Solna", "Sollentuna", "Botkyrka",
        "Haninge", "Tyresö", "Täby", "Danderyd", "Sundbyberg", "Nacka",
        "Bromma", "Vällingby", "Lidingö", "Nykvarn", "Upplands Väsby",
        "Vallentuna", "Österåker", "Värmdö", "Norrtälje", "Sigtuna",
        "Nynäshamn", "Ekerö", "Södertälje", "Salem", "Nyköping"
    ],
    "Uppsala": [
        "Uppsala", "Enköping", "Östhammar", "Tierp", "Älvkarleby",
        "Knivsta", "Heby", "Håbo"
    ],
    "Södermanland": [
        "Eskilstuna", "Nyköping", "Katrineholm", "Strängnäs", "Oxelösund",
        "Flen", "Trosa", "Gnesta", "Nyköping", "Södertälje"
    ],
    "Östergötland": [
        "Linköping", "Norrköping", "Motala", "Finspång", "Mjölby",
        "Mjölby", "Boxholm", "Åtvidaberg", "Valdemarsvik", "Söderköping",
        "Norrköping", "Vadstena", "Ödeshög", "Ydre"
    ],
    "Jönköping": [
        "Jönköping", "Värnamo", "Nässjö", "Tranås", "Vetlanda",
        "Eksjö", "Gislaved", "Sävsjö", "Vaggeryd", "Gnosjö",
        "Mullsjö", "Habo", "Aneby"
    ],
    "Kronoberg": [
        "Växjö", "Ljungby", "Alvesta", "Värnamo", "Tingsryd",
        "Uppvidinge", "Lessebo", "Markaryd", "Älmhult"
    ],
    "Kalmar": [
        "Kalmar", "Västervik", "Oskarshamn", "Nybro", "Hultsfred",
        "Mönsterås", "Emmaboda", "Torsås", "Mörbylånga", "Borgholm"
    ],
    "Gotland": [
        "Gotland"
    ],
    "Blekinge": [
        "Karlskrona", "Karlshamn", "Ronneby", "Sölvesborg", "Olofström"
    ],
    "Skåne": [
        "Malmö", "Helsingborg", "Lund", "Kristianstad", "Landskrona",
        "Trelleborg", "Ystad", "Eslöv", "Hässleholm", "Burlöv",
        "Kävlinge", "Lomma", "Svedala", "Staffanstorp", "Båstad",
        "Östra Göinge", "Örkelljunga", "Perstorp", "Klippan", "Åstorp",
        "Bjärred", "Höör", "Tomelilla", "Bromölla", "Osby",
        "Örkelljunga", "Hörby", "Höganäs", "Ängelholm", "Båstad",
        "Simrishamn", "Skurup", "Svalöv", "Svedala", "Trelleborg",
        "Vellinge", "Ystad", "Åstorp"
    ],
    "Halland": [
        "Halmstad", "Varberg", "Falkenberg", "Kungsbacka", "Laholm",
        "Hylte"
    ],
    "Västra Götaland": [
        "Göteborg", "Borås", "Trollhättan", "Uddevalla", "Lidköping",
        "Mariestad", "Skövde", "Falköping", "Tidaholm", "Hjo",
        "Töreboda", "Mellerud", "Bengtsfors", "Åmål", "Essunga",
        "Grästorp", "Gullspång", "Härryda", "Karlsborg", "Lerum",
        "Lilla Edet", "Mark", "Munkedal", "Orust", "Partille",
        "Sotenäs", "Stenungsund", "Strömstad", "Tanum", "Tjörn",
        "Uddevalla", "Vara", "Vårgårda", "Åmål", "Öckerö"
    ],
    "Värmland": [
        "Karlstad", "Arvika", "Kristinehamn", "Säffle", "Hagfors",
        "Filipstad", "Forshaga", "Grums", "Hammarö", "Kil",
        "Munkfors", "Storfors", "Sunne", "Torsby", "Årjäng"
    ],
    "Örebro": [
        "Örebro", "Karlskoga", "Lindesberg", "Kumla", "Hallsberg",
        "Degerfors", "Hällefors", "Laxå", "Lekeberg", "Nora",
        "Askersund"
    ],
    "Västmanland": [
        "Västerås", "Köping", "Sala", "Fagersta", "Surahammar",
        "Hallstahammar", "Kungsör", "Norberg", "Skinnskatteberg", "Surahammar"
    ],
    "Dalarna": [
        "Falun", "Borlänge", "Ludvika", "Avesta", "Mora",
        "Leksand", "Rättvik", "Orsa", "Älvdalen", "Gagnef",
        "Hedemora", "Malung-Sälen", "Smedjebacken", "Säter", "Vansbro"
    ],
    "Gävleborg": [
        "Gävle", "Sandviken", "Hudiksvall", "Bollnäs", "Söderhamn",
        "Ockelbo", "Hofors", "Ljusdal", "Nordanstig", "Ovanåker"
    ],
    "Västernorrland": [
        "Sundsvall", "Örnsköldsvik", "Härnösand", "Sollefteå", "Kramfors",
        "Timrå", "Ånge", "Örnsköldsvik"
    ],
    "Jämtland": [
        "Östersund", "Strömsund", "Ragunda", "Bräcke", "Krokom",
        "Berg", "Härjedalen", "Åre"
    ],
    "Västerbotten": [
        "Umeå", "Skellefteå", "Lycksele", "Vilhelmina", "Åsele",
        "Bjurholm", "Dorotea", "Malå", "Norsjö", "Robertsfors",
        "Sorsele", "Storuman", "Tärna", "Vindeln", "Vännäs"
    ],
    "Norrbotten": [
        "Luleå", "Kiruna", "Boden", "Gällivare", "Piteå",
        "Kalix", "Haparanda", "Överkalix", "Övertorneå", "Pajala",
        "Älvsbyn", "Arvidsjaur", "Arjeplog", "Jokkmokk"
    ]
}

# All regions (län) as a list
ALL_REGIONS = sorted(SWEDISH_REGIONS.keys())

# All municipalities (kommuner) flattened
ALL_MUNICIPALITIES = sorted(set(
    municipality
    for municipalities in SWEDISH_REGIONS.values()
    for municipality in municipalities
))


def get_municipalities_for_region(region: str) -> List[str]:
    """Get list of municipalities for a given region."""
    return sorted(SWEDISH_REGIONS.get(region, []))


def get_region_for_municipality(municipality: str) -> Optional[str]:
    """Get the region (län) for a given municipality."""
    for region, municipalities in SWEDISH_REGIONS.items():
        if municipality in municipalities:
            return region
    return None

