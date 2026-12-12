"""Writes data/sample_blogs.csv: small SYNTHETIC starter data. Replace with real blog posts."""
import csv
from pathlib import Path

POSTS = """
Data Science|Cleaning messy data with pandas|Missing values and duplicate rows ruin an analysis. This tutorial uses pandas in Python to clean a dataset, fix column types and prepare features.
Data Science|Understanding overfitting in machine learning|A model that memorises training data performs badly on new data. Cross validation and regularisation help your machine learning model generalise.
Data Science|A beginner guide to linear regression|Regression predicts a number from input variables. We fit a model with scikit-learn, inspect coefficients and measure error on a test set.
Data Science|Choosing the right chart for your dashboard|Good data visualization makes trends obvious. Compare bar charts, line charts and scatter plots and learn when Tableau dashboards help analysts.
Data Science|SQL window functions for analysts|Window functions let you rank rows and compute running totals. Every data analyst should practise SQL queries on real tables.
Data Science|Training a neural network with PyTorch|Deep learning starts with tensors. Build a neural network, define a loss function and train it with gradient descent on image data.
Data Science|Feature engineering that improves accuracy|Encoding categories and scaling numeric columns often matters more than the algorithm. We engineer features and compare model accuracy.
Data Science|Text classification with NLP|Natural language processing turns documents into vectors using TF-IDF. A classifier then predicts the topic of each article.
Data Science|K-means clustering explained|Clustering groups similar customers without labels. We standardise the dataset, pick the number of clusters and visualise segments.
Data Science|Statistics every data scientist needs|Probability distributions, hypothesis testing and confidence intervals are the base of sound analysis and honest experiments.
Data Science|Forecasting sales with time series|Trend and seasonality drive sales. We build a forecasting model in Python and evaluate predictions on recent months.
Web Development|Getting started with React hooks|React components manage state with hooks. This JavaScript tutorial builds a todo app in the browser using useState and useEffect.
Web Development|Responsive layouts with CSS grid|CSS grid and flexbox make a website adapt to phones and desktops. Write less HTML and control columns with media queries.
Web Development|Building a REST API with Node.js|Create routes, validate requests and return JSON from a Node.js server that your frontend application can call.
Web Development|Improving website loading speed|Compress images, lazy load scripts and cache assets so web pages render faster in every browser and rank better.
Web Development|Accessible HTML forms|Labels, focus states and error messages make forms usable for everyone. Semantic HTML helps screen readers understand the page.
Web Development|JavaScript async await explained|Promises handle network requests in the frontend. Async and await make asynchronous JavaScript code easier to read.
Web Development|Designing a blog with a headless CMS|A headless content management system serves posts through an API while a React frontend renders the website.
Web Development|TypeScript for large web apps|Static types catch bugs before they reach the browser. Migrate a JavaScript frontend codebase to TypeScript one file at a time.
Web Development|Server side rendering versus client rendering|Rendering pages on the server helps search engines and first paint, while client apps feel interactive after loading.
Web Development|Progressive web apps and service workers|A service worker caches pages so your web application works offline and can be installed from the browser.
Cloud & DevOps|Containerising a Python app with Docker|Write a Dockerfile, build an image and run containers so your application behaves the same on every server.
Cloud & DevOps|Kubernetes deployments for beginners|Pods, services and rolling updates let Kubernetes keep containers running and scale them across a cluster.
Cloud & DevOps|Setting up a CI/CD pipeline|Continuous integration runs tests on every commit and continuous delivery ships the build to production automatically.
Cloud & DevOps|Cutting your AWS bill|Right size cloud instances, delete unused volumes and use autoscaling to lower infrastructure cost on AWS.
Cloud & DevOps|Infrastructure as code with Terraform|Describe servers and networks in configuration files, review changes and apply them to the cloud repeatably.
Cloud & DevOps|Monitoring services in production|Collect metrics and logs, define alerts and dashboards so the operations team finds outages before users do.
Cloud & DevOps|Serverless functions explained|Serverless platforms run your code on demand, scale automatically and charge per request without managing servers.
Cloud & DevOps|Zero downtime releases|Blue green and canary deployment strategies move traffic gradually and allow a fast rollback in production.
Cloud & DevOps|Load balancing and autoscaling|A load balancer spreads requests across instances while autoscaling adds capacity during traffic spikes.
Cloud & DevOps|Managing secrets in pipelines|Keep credentials out of repositories. Store secrets in a vault and inject them into deployment jobs.
Cybersecurity|How to spot a phishing email|Attackers imitate trusted senders to steal passwords. Check links, sender addresses and urgent language before clicking.
Cybersecurity|Why you need two factor authentication|A stolen password is not enough when a second factor protects the account from hackers.
Cybersecurity|Encryption in simple words|Encryption scrambles data with keys so attackers who intercept traffic cannot read your private information.
Cybersecurity|Preventing SQL injection|Unsafe input lets attackers run database commands. Parameterised queries close this common security vulnerability.
Cybersecurity|Ransomware defence for small firms|Malware locks files and demands payment. Offline backups, patching and least privilege reduce the damage of an attack.
Cybersecurity|Securing your home wifi|Change default router passwords, enable strong encryption and update firmware to keep intruders off your network.
Cybersecurity|Password managers explained|A password manager creates unique strong passwords so one data breach does not expose every account.
Cybersecurity|Zero trust security|Verify every user and device, limit access and log activity instead of trusting anything inside the firewall.
Cybersecurity|Incident response checklist|When a breach happens, contain the threat, preserve logs, notify affected users and fix the vulnerability.
Cybersecurity|Hardening cloud storage|Public buckets leak data. Restrict access policies, enable encryption and audit permissions on cloud storage for security.
Finance|Making your first monthly budget|List income and expenses, set savings goals and track spending so money lasts the whole month.
Finance|Index funds for beginners|Investing in index funds gives broad stock market exposure with low fees and long term returns.
Finance|Building an emergency fund|Keep several months of expenses in a savings account to avoid debt when a job or health shock hits.
Finance|How compound interest works|Returns earn further returns, so early investment grows wealth far more than late contributions.
Finance|Paying off credit card debt|High interest debt drains income. Pay the costliest balance first and stop adding new charges.
Finance|Understanding income tax slabs|Know your tax bracket, deductions and filing dates to keep more of your salary legally.
Finance|SIP versus lump sum investment|A systematic investment plan spreads mutual fund purchases over time and reduces the risk of poor timing.
Finance|Reading a company balance sheet|Assets, liabilities and equity show financial strength before you buy shares in the stock market.
Finance|Retirement planning in your twenties|Start a pension contribution early, diversify between stocks and bonds and review the portfolio yearly.
Finance|Choosing term insurance|Compare premiums and claim settlement so your family has financial cover at a sensible cost.
Health|Yoga poses for desk workers|Gentle yoga stretches relieve neck and back stiffness after long hours of sitting and improve posture.
Health|Why sleep matters for your health|Regular sleep supports memory, mood and immunity. Reduce screens at night and keep a fixed bedtime.
Health|A simple strength training plan|Squats, pushups and rows twice a week build muscle. Warm up and rest to avoid injury during exercise.
Health|Managing stress with mindfulness|Breathing and meditation calm the mind, lower anxiety and support mental wellbeing.
Health|Eating a balanced diet|Good nutrition combines vegetables, protein, whole grains and water for steady energy and a healthy body.
Health|Walking for heart health|A daily brisk walk lowers blood pressure and supports a healthy heart without special equipment.
Health|Protecting your eyes from screen strain|Take breaks, blink often and adjust lighting to ease tired eyes. See a doctor if symptoms persist.
Health|Hydration in hot weather|Drink water through the day and watch for dizziness, which can signal heat exhaustion.
Health|Running your first five kilometres|Build fitness gradually with run and walk intervals, comfortable shoes and rest days.
Health|Healthy habits for students|Sleep, movement, regular meals and time outdoors help students focus and stay well.
Travel|Backpacking through Himachal on a budget|Take overnight buses, stay in hostels and trek to mountain villages during your trip.
Travel|Three days in Jaipur|Visit forts, palaces and bazaars with this itinerary for first time tourists to the city.
Travel|Packing light for long trips|A small backpack, layered clothes and a checklist make flights and train journeys easier.
Travel|Monsoon getaways in Kerala|Backwater cruises, tea hills and waterfalls make Kerala a lovely destination in the rains.
Travel|How to find cheap flights|Compare fares, stay flexible with dates and book early to cut the price of your holiday.
Travel|Solo travel safety tips|Share your itinerary, keep document copies and choose well reviewed hotels when exploring alone.
Travel|Weekend trek near Bengaluru|Start before sunrise for a short hike with views, carry water and respect the forest trail.
Travel|Visa and passport checklist|Check passport validity, visa rules and travel insurance before an international vacation.
Travel|Exploring Japan by train|Rail passes connect Tokyo, Kyoto and Osaka so visitors can see temples and cities comfortably.
Travel|Eating like a local on holiday|Street markets and family restaurants show a destination's culture better than tourist menus.
Food|Easy sourdough bread at home|Feed your starter, knead the dough and bake in a hot oven for a crisp crust.
Food|Authentic vegetable biryani recipe|Layer basmati rice with spiced vegetables, saffron and fried onions, then cook on low heat.
Food|Quick breakfast ideas|Poha, oats and egg toast are tasty recipes you can cook in fifteen minutes.
Food|Mastering chocolate cake|Measure flour and cocoa carefully, whisk the batter and check the cake with a skewer while baking.
Food|A guide to Indian spices|Cumin, turmeric and coriander add flavour. Roast and grind spices fresh for better curry.
Food|Making fresh pasta|Flour and eggs become silky pasta. Roll thin, cut ribbons and boil briefly with sauce.
Food|Meal prep for busy weeks|Cook grains, beans and sauces on Sunday to assemble healthy lunches with good nutrition.
Food|South Indian filter coffee|Brew a strong decoction in a steel filter and mix with hot frothy milk.
Food|Homemade paneer|Curdle boiling milk with lemon, strain the curds and press them for soft paneer in the kitchen.
Food|Summer mango desserts|Turn ripe mangoes into kulfi, shrikhand and chilled puddings with cardamom.
Data Science;Web Development|Serving a machine learning model in a web app|Wrap a trained scikit-learn model in an API and call it from a React frontend to show predictions.
Data Science;Cloud & DevOps|MLOps: deploying models with Docker|Package a machine learning model in a Docker container, version the data and monitor drift in production.
Data Science;Finance|Predicting stock returns with Python|We analyse stock market data with pandas, build a regression model and explain why investing forecasts are uncertain.
Data Science;Health|Machine learning in disease screening|Classifiers trained on patient data can help doctors flag health risks, but predictions need clinical validation.
Cybersecurity;Cloud & DevOps|DevSecOps in your pipeline|Scan dependencies and container images for vulnerabilities inside the CI/CD pipeline before deployment.
Cybersecurity;Web Development|Stopping cross site scripting|Escape user input and set a content security policy so attackers cannot run JavaScript in your web page.
Health;Food|High protein vegetarian recipes|Cook lentils, paneer and chickpeas into meals that support nutrition and muscle recovery.
Travel;Food|A street food trail in Lucknow|Taste kebabs and chaat while exploring old city lanes on a weekend trip.
Travel;Finance|Budgeting for a Europe trip|Plan savings, compare forex card fees and track daily spending during your holiday.
Cloud & DevOps;Web Development|Deploying a website with GitHub Actions|Build your frontend on every push and publish the site to cloud hosting automatically.
"""

def main():
    out = Path(__file__).with_name("sample_blogs.csv")
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["title", "content", "labels"])
        for line in POSTS.strip().splitlines():
            labels, title, content = line.split("|")
            w.writerow([title, content, labels])
    print("wrote", out)

if __name__ == "__main__":
    main()
