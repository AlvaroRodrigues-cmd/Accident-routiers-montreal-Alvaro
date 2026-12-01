TYPE_VICTIMES = {
    "Nombre de morts": "NB_MORTS",
    "Nombre de blessés graves": "NB_BLESSES_GRAVES",
    "Nombre de blessés légers": "NB_BLESSES_LEGERS",
    "Nombre total de victimes": "NB_VICTIMES_TOTAL",
    "Nombre de victimes piétons": "NB_VICTIMES_PIETON",
    "Nombre de victimes moto": "NB_VICTIMES_MOTO",
    "Nombre de victimes vélo": "NB_VICTIMES_VELO"
}

MOIS = [
    "Janvier", "Février", "Mars", 
    "Avril", "Mai", "Juin", 
    "Juillet", "Août", "Septembre", 
    "Octobre", "Novembre", "Décembre"
]

JOURNEES = [
    "Lundi", "Mardi", "Mercredi",
    "Jeudi", "Vendredi", "Samedi", "Dimanche"
]

def get_year_list(min_year : int, max_year : int) -> list[str]:
    return [str(year) for year in range(min_year, max_year + 1)]
