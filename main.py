import csv
import json

import requests

csv_file_path = "./db.csv"


def main():
    request_output = requests.get("https://ringsdb.com/api/public/cards/", {})
    # request_output = requests.get("https://ringsdb.com/api/public/card/01001", {})

    # Maps the table column names to the JSON keys of the request output.
    # The "Starting Threat/Cost" column is a special case that will be handled separately.
    output_map = {
        "Card Type": "type_name",
        "Card Name": "name",
        "Copies": "quantity",
        "Ability": "text",
        "Traits": "traits",
        "Keywords": "keyword",
        "Starting Threat/Cost": "REMOVE",
        "WP": "willpower",
        "A": "attack",
        "D": "defense",
        "HP": "health",
        "Sphere": "sphere_name",
        "Set": "packs",
        # "Flavor Text": "flavor",
        # "Unique?": "is_unique",
    }

    # List of all of the keywords that are present on the cards.
    keywords = [
        "Sentinel.",
        "Ranged.",
        "Restricted.",
        "Guarded (enemy or location).",
        "Guarded (enemy).",
        "Guarded (location).",
        "Defense.",
        "Surge.",
        "Encounter.",
    ]

    # List of packs to filter by that you own.
    # Pack codes can be found using get_packs.py
    owned_packs = [
        "Core",
        "RevCore",
        "HfG",
        "CatC",
        "JtR",
        "HoEM",
        "TDM",
        "RtM",
        "KD",
        "HoN",
        "TLR",
        "WoE",
        "EfMG",
        "AtE",
        "ToR",
        "BoCD",
        "TDR",
        "TWoR",
        "TWH",
        "RAR",
        "FitN",
        "TGoF",
        "MG",
        "TFoW",
        "TBR",
        "TRD",
        "ToS",
        "LoS",
        "FotW",
        "MoF",
    ]

    output = {key: [] for key in output_map}

    # Remove the "REMOVE" keys from the ouput map
    output_map = {key: value for key, value in output_map.items() if value != "REMOVE"}

    # print(request_output.text)

    for item in request_output.json():
        # print(item["type_name"])
        is_owned = False
        card_count = 0
        packs = ""

        for pack in item["packs"]:
            if pack["pack_code"] in owned_packs:
                is_owned = True
                card_count += int(pack["quantity"])
                packs += f"{pack['pack_name']}, "

        item["quantity"] = card_count
        item["packs"] = packs.strip(", ")

        # Remove the bold from the text field
        item["text"] = (
            item["text"]
            .replace("<b>", " ")
            .replace("</b>", " ")
            .replace("<i>", " ")
            .replace("</i>", " ")
            .replace("  ", " ")
        )

        # Add an astrix to for cards that are unique
        if item["is_unique"]:
            item["name"] = f"{item['name']}*"

        # Extract the keywords from the text.
        item["keyword"] = ""
        for keyword in keywords:
            if keyword in item["text"]:
                if item["keyword"] == "":
                    item["keyword"] = keyword
                else:
                    item["keyword"] += f" {keyword}"
                item["text"] = item["text"].replace(keyword, "")
        # Remove any starting \n from the text field.
        item["text"] = item["text"].lstrip()
        item["text"] = item["text"].lstrip("\n")
        item["text"] = item["text"].lstrip()

        # Get the cost and threat of the card
        cost = item.get("cost", 0)
        threat = item.get("threat", 0)
        # if item["name"] == "Flame of Anor" or cost == "X" or threat == "X":
        try:
            cost = int(cost)
        except ValueError:
            print(f"Cost is not an integer for card {item['name']}: {cost}")
        try:
            threat = int(threat)
        except ValueError:
            print(f"Threat is not an integer for card {item['name']}: {threat}")

        if is_owned:
            if cost == "X" or threat == "X":
                output["Starting Threat/Cost"].append("X")
            elif cost == "-" or threat == "-":
                output["Starting Threat/Cost"].append("-")
            elif cost > 0:
                output["Starting Threat/Cost"].append(cost)
            elif threat > 0:
                output["Starting Threat/Cost"].append(threat)
            else:
                output["Starting Threat/Cost"].append(0)
            for key, value in output_map.items():
                try:
                    output[key].append(item[value])
                except KeyError as e:
                    output[key].append(0)
                    print(f"KeyError: {e} for item {item['name']}")

    # Write the output to a CSV file
    with open(csv_file_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(output.keys())
        writer.writerows(zip(*output.values()))


if __name__ == "__main__":
    main()
