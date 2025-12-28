import json

def load_data(filename):
    with open(filename, "r") as f:
        return json.load(f)

# PEOPLE YOU MAY KNOW (Mutual Friends Logic)
def find_people_you_may_know(user_id, data):
    user_friends = {}
    user_names = {}

    for user in data["users"]:
        user_friends[user["id"]] = set(user["friends"])
        user_names[user["id"]] = user["name"]

    if user_id not in user_friends:
        return []

    direct_friends = user_friends[user_id]
    suggestions = {}   

    for friend in direct_friends:
        for mutual in user_friends.get(friend, []):
            if mutual != user_id and mutual not in direct_friends:
                suggestions.setdefault(mutual, []).append(friend)

    sorted_suggestions = sorted(
        suggestions.items(),
        key=lambda x: len(x[1]),
        reverse=True
    )

    result = []
    for suggested_id, mutual_ids in sorted_suggestions:
        result.append({
            "id": suggested_id,
            "name": user_names.get(suggested_id, "Unknown"),
            "mutual_friends": [
                {
                    "id": mid,
                    "name": user_names.get(mid, "Unknown")
                }
                for mid in mutual_ids
            ]
        })

    return result


# PAGES YOU MIGHT LIKE (Collaborative Filtering)
def recommend_pages(user_id, data):
    user_pages = {}   
    page_names = {}   

    for page in data["pages"]:
        page_names[page["id"]] = page["name"]

    for user in data["users"]:
        user_pages[user["id"]] = set(user["liked_pages"])

    if user_id not in user_pages:
        return []

    target_pages = user_pages[user_id]
    recommendations = {}  

    for other_user, other_pages in user_pages.items():
        if other_user == user_id:
            continue

        common_pages = target_pages & other_pages
        if not common_pages:
            continue

        for page in other_pages - target_pages:
            recommendations[page] = recommendations.get(page, 0) + len(common_pages)

    sorted_pages = sorted(
        recommendations.items(),
        key=lambda x: x[1],
        reverse=True
    )

    result = []
    for page_id, score in sorted_pages:
        result.append({
            "page_id": page_id,
            "page_name": page_names.get(page_id, "Unknown"),
            "score": score
        })

    return result

# RUN
data = load_data("user_data.json")
user_id = int(input("Enter your user_id: "))

people_recommendations = find_people_you_may_know(user_id, data)
page_recommendations = recommend_pages(user_id, data)

print(f"\nPeople you may know for User {user_id}:\n")
for r in people_recommendations:
    print(f"Suggested User: {r['name']} (ID: {r['id']})")
    print("Mutual Friends:")
    for mf in r["mutual_friends"]:
        print(f"  - {mf['name']} (ID: {mf['id']})")
    print("-" * 30)

print(f"\nPages you might like for User {user_id}:\n")
for p in page_recommendations:
    print(f"{p['page_name']} (Page ID: {p['page_id']} | Score: {p['score']})")
