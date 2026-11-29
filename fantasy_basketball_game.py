import requests
from bs4 import BeautifulSoup
from datetime import datetime

# Fetch team data (school names and wins)
def fetch_teams_and_wins():
    url = "https://www.sports-reference.com/cbb/seasons/men/2027-school-stats.html"
    response = requests.get(url)

    if response.status_code != 200:
        print(f"Failed to retrieve data: {response.status_code}")
        return {}

    soup = BeautifulSoup(response.content, 'html.parser')
    table = soup.find('table', {'id': 'basic_school_stats'})

    if not table:
        print("Could not find the table on the page.")
        return {}

    teams_and_wins = {}
    for row in table.find('tbody').find_all('tr'):
        cells = row.find_all('td')
        if len(cells) > 2:
            school_name = cells[0].text.strip()
            overall_wins = cells[2].text.strip()

            if school_name.endswith('NCAA'):
                school_name = school_name[:-4].strip()

            if overall_wins.isdigit():
                teams_and_wins[school_name] = int(overall_wins)

    return teams_and_wins


def generate_html_output(owner_teams, owner_totals):
    sorted_owners = sorted(owner_totals.items(), key=lambda x: x[1], reverse=True)

    place_labels = {0: "1st", 1: "2nd", 2: "3rd"}

    owner_names = {owner: OWNER_NAMES.get(owner, owner) for owner in owner_teams}

    team_values = []
    low_cost_teams = []

    for owner, teams in owner_teams.items():
        for team_name, wins, cost in teams:
            value = wins - cost
            team_values.append((owner, team_name, wins, cost, value))
            if cost <= 1:
                low_cost_teams.append((owner, team_name, wins, cost))

    team_values = sorted(team_values, key=lambda x: x[4], reverse=True)[:5]
    low_cost_teams = sorted(low_cost_teams, key=lambda x: x[2], reverse=True)[:5]

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # (HTML TEMPLATE UNCHANGED — KEEPING EXACTLY AS ORIGINAL)
    html_template = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Fantasy Basketball Results</title>
        <style>
            .container {{
                display: flex;
                flex-wrap: wrap;
                justify-content: space-around;
            }}
            .row {{
                display: flex;
                width: 100%;
                justify-content: space-around;
                margin-bottom: 20px;
            }}
            table {{
                width: 50%;
                border-collapse: collapse;
                margin: 20px auto;
                word-wrap: break-word;
            }}
            table, th, td {{
                border: 1px solid black;
            }}
            th, td {{
                padding: 10px;
                text-align: center;
                word-break: break-word;
            }}
            .ranking-table {{
                margin: 20px auto;
                text-align: center;
            }}
            h1 {{
                text-align: center;
            }}
            .timestamp {{
                text-align: left;
                font-weight: bold;
                margin: 10px 0;
            }}
        </style>
    </head>
    <body>
        <div class="timestamp">
            <p>Last updated: {timestamp}</p>
        </div>
        <div class="ranking-table">
            <table>
                <tr>
                    <th>Owner</th>
                    <th>Total Points</th>
                </tr>
                {ranking_rows}
            </table>
        </div>
        <div class="ranking-table">
            <h2>Top 5 Teams by Value (Wins - Cost)</h2>
            <table>
                <tr>
                    <th>Owner</th>
                    <th>Team</th>
                    <th>Wins</th>
                    <th>Cost</th>
                    <th>Value</th>
                </tr>
                {value_rows}
            </table>
        </div>
        <div class="ranking-table">
            <h2>Most Wins with Cost ≤ 1</h2>
            <table>
                <tr>
                    <th>Owner</th>
                    <th>Team</th>
                    <th>Wins</th>
                    <th>Cost</th>
                </tr>
                {low_cost_rows}
            </table>
        </div>
        <h1>Rankings</h1>
        <div class="container">
            {owner_tables}
        </div>
    </body>
    </html>
    '''

    value_rows = ""
    for owner, team_name, wins, cost, value in team_values:
        owner_name = owner_names[owner]
        value_rows += f"<tr><td>{owner_name}</td><td>{team_name}</td><td>{wins}</td><td>{cost:.2f}</td><td>{value:.2f}</td></tr>"

    low_cost_rows = ""
    for owner, team_name, wins, cost in low_cost_teams:
        owner_name = owner_names[owner]
        low_cost_rows += f"<tr><td>{owner_name}</td><td>{team_name}</td><td>{wins}</td><td>{cost:.2f}</td></tr>"

    ranking_rows = ""
    for i, (owner, total_points) in enumerate(sorted_owners):
        owner_name = owner_names[owner]
        ranking_rows += f"<tr><td>{owner_name}</td><td>{total_points}</td></tr>"

    owner_tables = ""
    owner_counter = 0

    for i, (owner, _) in enumerate(sorted_owners):
        teams = owner_teams[owner]
        total_points = sum([team[1] for team in teams])

        place = f" ({place_labels[i]})" if i in place_labels else ""

        owner_table = f"<table><caption><h2>{owner_names[owner]}{place}</h2></caption>"
        owner_table += "<tr><th>Teams</th><th>Points</th><th>Cost</th></tr>"

        for team_name, points, cost in teams:
            owner_table += f"<tr><td class='team-col'>{team_name}</td><td class='points-col'>{points}</td><td class='cost-col'>{cost}</td></tr>"

        total_points = str(total_points)[:3]
        owner_table += f"<tr><td>Total</td><td>{total_points}</td><td>-</td></tr>"
        owner_table += "</table>"

        if owner_counter % 3 == 0:
            owner_tables += f"<div class='row'>{owner_table}"
        else:
            owner_tables += f"{owner_table}"

        if owner_counter % 3 == 2:
            owner_tables += "</div>"

        owner_counter += 1

    if owner_counter % 3 != 0:
        owner_tables += "</div>"

    html_content = html_template.format(
        value_rows=value_rows,
        low_cost_rows=low_cost_rows,
        ranking_rows=ranking_rows,
        owner_tables=owner_tables,
        timestamp=timestamp
    )

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html_content)

    print("Results have been saved to 'index.html'.")


OWNER_NAMES = {
    "Owner 1": "Dan + Rick",
    "Owner 2": "JJ Stevens",
    "Owner 3": "Griffin Hawk",
    "Owner 4": "Collin + ty",
    "Owner 5": "E-3",
    "Owner 6": "M- Bears",
    "Owner 7": "MT Beers",
    "Owner 8": "Worthy",
    "Owner 9": "Leonard",
    "Owner 10": "Leb 1",
    "Owner 11": "Leb 2",
    "Owner 12": "Team Jody",
    "Owner 13": "Mark-Brandon",
    "Owner 14": "JD",
    "Owner 15": "John H",
    "Owner 16": "Doug P",
    "Owner 17": "Bryan F Zoom",
    "Owner 18": "Chad Zoom",
    "Owner 19": "Larry Mruz",
    "Owner 20": "Booty Posse",
    "Owner 21": "Ody",
}

# Each pick is (display name, price, Sports-Reference name, optional alternate names).
DRAFT_PICKS = {
    "Owner 1": [
        ('Missouri', 5.5, 'Missouri'),
        ('Tennessee', 9.0, 'Tennessee'),
        ('BYU', 8.5, 'Brigham Young', 'BYU'),
        ('Georgetown', 5.0, 'Georgetown'),
        ('UAB', 1.0, 'UAB'),
        ('San Francisco', 0.25, 'San Francisco'),
        ('UC San Diego', 2.5, 'UC San Diego'),
        ('Miami (OH)', 11.5, 'Miami (OH)'),
        ('Arkansas State', 5.0, 'Arkansas State'),
        ('Purdue', 1.0, 'Purdue'),
    ],
    "Owner 2": [
        ('Texas', 11.5, 'Texas'),
        ('Notre Dame', 6.5, 'Notre Dame'),
        ('San Diego State', 5.0, 'San Diego State'),
        ('Davidson', 3.0, 'Davidson'),
        ('Charlotte', 4.0, 'Charlotte'),
        ('Cal State Fullerton', 1.5, 'Cal State Fullerton'),
        ('Old Dominion', 6.5, 'Old Dominion'),
        ('Queens (NC)', 3.5, 'Queens (NC)', 'Queens', 'Queens University'),
        ('Iowa', 5.5, 'Iowa'),
        ('Villanova', 3.0, 'Villanova'),
    ],
    "Owner 3": [
        ('Alabama', 8.0, 'Alabama'),
        ('Iowa State', 8.5, 'Iowa State'),
        ('Seton Hall', 4.0, 'Seton Hall'),
        ('NC State', 6.5, 'NC State', 'North Carolina State'),
        ('Texas State', 7.0, 'Texas State'),
        ('UTEP', 1.0, 'UTEP'),
        ('Ohio', 3.5, 'Ohio'),
        ('Marshall', 1.0, 'Marshall'),
        ('East Tennessee State', 4.5, 'East Tennessee State'),
        ('UT Arlington', 6.0, 'UT Arlington'),
    ],
    "Owner 4": [
        ('Auburn', 2.5, 'Auburn'),
        ('LSU', 6.5, 'Louisiana State', 'LSU'),
        ('Rhode Island', 3.5, 'Rhode Island'),
        ('Stony Brook', 1.5, 'Stony Brook'),
        ('Lamar', 4.5, 'Lamar'),
        ('Fairfield', 1.5, 'Fairfield'),
        ('Indiana', 8.5, 'Indiana'),
        ('Baylor', 7.5, 'Baylor'),
        ('Marquette', 6.5, 'Marquette'),
        ('Florida State', 6.5, 'Florida State'),
    ],
    "Owner 5": [
        ('Oklahoma', 0.25, 'Oklahoma'),
        ('USC', 10.0, 'Southern California', 'USC'),
        ('Drake', 1.0, 'Drake'),
        ('Towson', 0.25, 'Towson'),
        ('Appalachian State', 0.5, 'Appalachian State'),
        ('Michigan', 3.0, 'Michigan'),
        ('Cincinnati', 7.5, 'Cincinnati'),
        ('Miami (FL)', 8.0, 'Miami (FL)'),
        ('Virginia', 15.0, 'Virginia'),
        ('Fordham', 4.5, 'Fordham'),
    ],
    "Owner 6": [
        ('Minnesota', 8.0, 'Minnesota'),
        ('West Virginia', 7.0, 'West Virginia'),
        ('St. Bonaventure', 5.0, 'St. Bonaventure'),
        ('Illinois State', 5.0, 'Illinois State'),
        ('Florida Atlantic', 2.0, 'Florida Atlantic'),
        ('Pacific', 3.0, 'Pacific'),
        ('Montana State', 7.0, 'Montana State'),
        ('Portland State', 2.0, 'Portland State'),
        ('Tennessee Tech', 8.0, 'Tennessee Tech'),
        ('UT Rio Grande Valley', 0.25, 'Texas–Rio Grande Valley', 'UT Rio Grande Valley', 'Texas-Rio Grande Valley', 'UTRGV'),
    ],
    "Owner 7": [
        ('TCU', 7.0, 'Texas Christian', 'TCU'),
        ('Texas Tech', 10.0, 'Texas Tech'),
        ('Wake Forest', 2.0, 'Wake Forest'),
        ('Nevada', 8.0, 'Nevada'),
        ('North Texas', 4.0, 'North Texas'),
        ('UC Irvine', 6.0, 'UC Irvine'),
        ('Kennesaw State', 4.0, 'Kennesaw State'),
        ('William & Mary', 2.5, 'William & Mary'),
        ('Northern Kentucky', 0.25, 'Northern Kentucky'),
        ('St. Thomas (MN)', 6.0, 'St. Thomas', 'St. Thomas (MN)'),
    ],
    "Owner 8": [
        ('Houston', 18.0, 'Houston'),
        ('Creighton', 8.0, 'Creighton'),
        ('Wichita State', 10.0, 'Wichita State'),
        ('Penn', 1.0, 'Pennsylvania', 'Penn'),
        ('Utah Valley', 7.0, 'Utah Valley'),
        ('Sam Houston State', 4.0, 'Sam Houston', 'Sam Houston State'),
        ('Green Bay', 0.25, 'Green Bay'),
        ('Nebraska Omaha', 0.25, 'Omaha', 'Nebraska Omaha'),
        ('Little Rock', 0.5, 'Little Rock', 'Arkansas-Little Rock'),
        ('Florida Gulf Coast', 1.0, 'Florida Gulf Coast'),
    ],
    "Owner 9": [
        ('Florida', 17.0, 'Florida'),
        ('Illinois', 18.0, 'Illinois'),
        ('Ohio State', 6.5, 'Ohio State'),
        ('Butler', 3.0, 'Butler'),
        ('Clemson', 1.0, 'Clemson'),
        ('Duquesne', 1.5, 'Duquesne'),
        ('Northern Iowa', 0.25, 'Northern Iowa'),
        ('Yale', 0.5, 'Yale'),
        ('Massachusetts', 0.75, 'Massachusetts', 'UMass'),
        ('Weber State', 1.5, 'Weber State'),
    ],
    "Owner 10": [
        ('Maryland', 1.5, 'Maryland'),
        ('Nebraska', 12.0, 'Nebraska'),
        ('Colorado State', 0.25, 'Colorado State'),
        ('Dayton', 3.0, 'Dayton'),
        ('Saint Louis', 9.5, 'Saint Louis', 'St. Louis'),
        ('Valparaiso', 2.5, 'Valparaiso'),
        ('Santa Clara', 8.0, 'Santa Clara'),
        ('Akron', 10.0, 'Akron'),
        ('Ball State', 0.25, 'Ball State'),
        ('Toledo', 0.25, 'Toledo'),
    ],
    "Owner 11": [
        ('Oregon', 0.75, 'Oregon'),
        ('California', 0.25, 'California'),
        ('North Carolina', 5.0, 'North Carolina'),
        ('VCU', 9.5, 'Virginia Commonwealth', 'VCU'),
        ('New Mexico', 7.5, 'New Mexico'),
        ('South Florida', 3.5, 'South Florida'),
        ('Eastern Michigan', 1.0, 'Eastern Michigan'),
        ('UNC Wilmington', 11.5, 'UNC Wilmington', 'North Carolina-Wilmington'),
        ('Eastern Washington', 1.5, 'Eastern Washington'),
        ('McNeese State', 9.5, 'McNeese', 'McNeese State'),
    ],
    "Owner 12": [
        ('Kansas', 16.0, 'Kansas'),
        ('George Mason', 5.0, 'George Mason'),
        ('Richmond', 0.25, 'Richmond'),
        ('Murray State', 12.0, 'Murray State'),
        ('South Alabama', 0.25, 'South Alabama'),
        ('Wright State', 10.0, 'Wright State'),
        ('Austin Peay', 0.25, 'Austin Peay'),
        ('Boston University', 4.0, 'Boston University'),
        ('Central Connecticut State', 0.25, 'Central Connecticut State'),
        ('Alabama A&M', 2.0, 'Alabama A&M'),
    ],
    "Owner 13": [
        ('Georgia', 5.5, 'Georgia'),
        ('Texas A&M', 7.5, 'Texas A&M'),
        ('Wisconsin', 0.25, 'Wisconsin'),
        ('Arizona State', 5.5, 'Arizona State'),
        ('Xavier', 5.5, 'Xavier'),
        ('Duke', 12.5, 'Duke'),
        ('Pittsburgh', 6.5, 'Pittsburgh'),
        ('Columbia', 4.0, 'Columbia'),
        ('Louisiana Tech', 1.0, 'Louisiana Tech'),
        ('Longwood', 1.75, 'Longwood'),
    ],
    "Owner 14": [
        ('Memphis', 8.0, 'Memphis'),
        ('San Diego', 3.5, 'San Diego'),
        ('UC Santa Barbara', 11.5, 'UC Santa Barbara'),
        ('Houston Christian', 2.0, 'Houston Christian'),
        ('Northern Illinois', 2.5, 'Northern Illinois'),
        ('Central Arkansas', 6.5, 'Central Arkansas'),
        ('American', 5.5, 'American'),
        ('Lehigh', 0.5, 'Lehigh'),
        ('Siena', 6.0, 'Siena'),
        ('Vermont', 4.0, 'Vermont'),
    ],
    "Owner 15": [
        ('South Carolina', 1.0, 'South Carolina'),
        ('Connecticut', 13.5, 'Connecticut'),
        ('George Washington', 5.0, 'George Washington'),
        ('Illinois-Chicago', 5.0, 'Illinois–Chicago', 'Illinois-Chicago', 'UIC', 'Illinois Chicago'),
        ('Tulsa', 4.0, 'Tulsa'),
        ('Troy', 0.25, 'Troy'),
        ('High Point', 15.0, 'High Point'),
        ('North Dakota State', 0.25, 'North Dakota State'),
        ('Merrimack', 0.25, 'Merrimack'),
        ('Howard', 5.0, 'Howard'),
    ],
    "Owner 16": [
        ('Arkansas', 5.5, 'Arkansas'),
        ('Colorado', 1.5, 'Colorado'),
        ('UCF', 1.0, 'UCF'),
        ('Providence', 4.5, 'Providence'),
        ('Gonzaga', 15.5, 'Gonzaga'),
        ("St. Joseph's", 2.0, "Saint Joseph's", "St. Joseph's"),
        ('Western Kentucky', 8.0, 'Western Kentucky'),
        ('Hofstra', 1.5, 'Hofstra'),
        ('Furman', 10.0, 'Furman'),
        ('Lipscomb', 0.25, 'Lipscomb'),
    ],
    "Owner 17": [
        ('Vanderbilt', 12.0, 'Vanderbilt'),
        ('Rutgers', 2.0, 'Rutgers'),
        ('DePaul', 6.5, 'DePaul'),
        ('SMU', 6.5, 'Southern Methodist', 'SMU'),
        ('Florida International', 1.0, 'Florida International'),
        ('Middle Tennessee', 1.0, 'Middle Tennessee'),
        ('Western Michigan', 5.0, 'Western Michigan'),
        ('College of Charleston', 7.5, 'College of Charleston', 'Charleston'),
        ('Tennessee Martin', 4.5, 'Tennessee–Martin', 'Tennessee-Martin', 'Tennessee Martin'),
        ('Charlotte', 4.0, 'Charlotte'),
    ],
    "Owner 18": [
        ('Michigan State', 10.0, 'Michigan State'),
        ('Arizona', 10.0, 'Arizona'),
        ('Virginia Tech', 7.0, 'Virginia Tech'),
        ('Pepperdine', 2.0, 'Pepperdine'),
        ('Seattle', 4.0, 'Seattle', 'Seattle University'),
        ('Liberty', 5.5, 'Liberty'),
        ('Chattanooga', 1.0, 'Chattanooga'),
        ('Samford', 0.5, 'Samford'),
        ('Colgate', 3.0, 'Colgate'),
        ('UMass Lowell', 6.0, 'Massachusetts–Lowell', 'UMass Lowell', 'Massachusetts-Lowell', 'Massachusetts Lowell'),
    ],
    "Owner 19": [
        ('Louisville', 6.0, 'Louisville'),
        ('Oklahoma State', 7.5, 'Oklahoma State'),
        ('Grand Canyon', 12.0, 'Grand Canyon'),
        ('James Madison', 10.0, 'James Madison'),
        ('Stephen F. Austin', 8.0, 'Stephen F. Austin'),
        ('Purdue Fort Wayne', 0.25, 'Purdue Fort Wayne'),
        ('Kansas City', 0.25, 'Kansas City', 'Missouri-Kansas City', 'UMKC'),
        ('Tarleton State', 1.5, 'Tarleton State'),
        ('Bethune-Cookman', 0.25, 'Bethune-Cookman', 'Bethune–Cookman'),
        ('Grambling', 0.25, 'Grambling', 'Grambling State'),
    ],
    "Owner 20": [
        ('Mississippi', 7.0, 'Mississippi'),
        ('UCLA', 12.5, 'UCLA'),
        ('Boston College', 3.0, 'Boston College'),
        ('UNLV', 4.5, 'Nevada–Las Vegas', 'Nevada-Las Vegas', 'UNLV'),
        ('Belmont', 3.0, 'Belmont'),
        ("Saint Mary's", 10.5, "Saint Mary's"),
        ('Princeton', 0.5, 'Princeton'),
        ('Montana', 0.25, 'Montana'),
        ('South Dakota State', 6.5, 'South Dakota State'),
        ('Tennessee State', 2.25, 'Tennessee State'),
    ],
    "Owner 21": [
        ('Kentucky', 2.0, 'Kentucky'),
        ('Mississippi State', 0.5, 'Mississippi State'),
        ("St. John's (NY)", 13.0, "St. John's (NY)"),
        ('Stanford', 0.75, 'Stanford'),
        ('Syracuse', 4.0, 'Syracuse'),
        ('Boise State', 2.5, 'Boise State'),
        ('Oregon State', 8.5, 'Oregon State'),
        ('Utah State', 12.5, 'Utah State'),
        ('Wyoming', 6.0, 'Wyoming'),
        ('Iona', 0.25, 'Iona'),
    ],
}


def run_fantasy_basketball_game():
    teams_and_wins = fetch_teams_and_wins()
    if not teams_and_wins:
        raise SystemExit("No school wins were retrieved. Standings were not updated.")

    owner_teams = {}
    missing_schools = []
    for owner, picks in DRAFT_PICKS.items():
        owner_teams[owner] = []
        for school, price, *lookup_names in picks:
            wins = next((teams_and_wins[name] for name in lookup_names if name in teams_and_wins), None)
            if wins is None:
                missing_schools.append(f"{school} ({owner})")
                continue
            owner_teams[owner].append((school, wins, price))

    if missing_schools:
        raise SystemExit("Standings were not updated. Missing wins for " + ", ".join(missing_schools))

    owner_totals = {
        owner: sum([team[1] for team in teams])
        for owner, teams in owner_teams.items()
    }

    generate_html_output(owner_teams, owner_totals)


if __name__ == "__main__":
    run_fantasy_basketball_game()
