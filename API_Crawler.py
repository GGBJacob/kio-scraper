import requests
import json
import time

API_URL = "https://www.saos.org.pl/api/search/judgments"


def get_saos_judgments_via_api():
    all_results = []

    params = {
        "courtType": "NATIONAL_APPEAL_CHAMBER",
        "pageSize": 100,
        "pageNumber": 0,
        "judgmentDateFrom": "2007-01-01",
        "judgmentDateTo": "2007-12-31",
        "sortingField": "JUDGMENT_DATE",
        "sortingDirection": "DESC"
    }

    print("Rozpoczynam pobieranie danych z API SAOS...")

    while True:
        print(f"Pobieranie strony {params['pageNumber']}...")
        response = requests.get(API_URL, params=params)

        if response.status_code != 200:
            print(f"Błąd API : {response.status_code}")
            break

        data = response.json()

        items = data.get('items', [])

        if not items:
            print("Brak więcej wyników. Zakończono paginację.")
            break

        for item in items:
            processed_item = {}

            processed_item['typ'] = item.get('judgmentType', None)
            processed_item['sygnatury'] = [sig.get('caseNumber', '') for sig in item.get('courtCases', [])]
            processed_item['data_orzeczenia'] = item.get('judgmentDate', None)

            judges = item.get('judges', [])
            processed_item['sklad_sedziowski'] = [judge.get('name') for judge in judges]

            processed_item['orzeczenia_przywolujace_liczba'] = len(item.get('referencedRegulations', []))

            processed_item['przewodniczacy'] = next((j.get('name') for j in judges if 'PRESIDING_JUDGE' in j.get('specialRoles', [])), None)
            processed_item['protokolant'] = next((j.get('name') for j in judges if 'REPORTING_JUDGE' in j.get('specialRoles', [])), None)

            #Uzadasnienie i samą treść wyroku/postanowienie będzie trzeba scrapować :/
            #processed_item['postanowienia'] = item.get('textContent', None)
            #processed_item['uzasadnienie'] = item.get('textContent', None)

            all_results.append(processed_item)

        if len(items) < params["pageSize"]:
            print("Pobrano ostatnią paczkę danych.")
            break

        params["pageNumber"] += 1

        time.sleep(0.5)

    with open('kio_orzeczenia.json', 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=4)

    print(f"Sukces! Zapisano {len(all_results)} orzeczeń do pliku kio_orzeczenia_api.json.")


if __name__ == "__main__":
    get_saos_judgments_via_api()