"""
EcoVerse - Seed Data
Populates the database with schools, lessons, quizzes, tasks, badges, and demo users.
"""
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from app.auth import hash_password
from app.models.models import (
    School, User, UserRole, Lesson, Quiz, QuizQuestion,
    Task, TaskCategory, TaskDifficulty, Badge,
)


def seed_database(db: Session):
    """Populate database with initial data. Skips if data already exists."""
    if db.query(School).count() > 0:
        print("⏭️  Database already seeded. Skipping.")
        return

    print("🌱 Seeding database...")

    # ─── Schools ─────────────────────────────────────────
    schools = [
        School(name="Green Valley Public School", code="GVPS2024", city="Pune", state="Maharashtra"),
        School(name="Eco Scholars Academy", code="ESA2024", city="Mumbai", state="Maharashtra"),
        School(name="Sunrise International School", code="SIS2024", city="Bangalore", state="Karnataka"),
        School(name="Heritage Green School", code="HGS2024", city="Delhi", state="Delhi"),
        School(name="Lotus Academy", code="LA2024", city="Pune", state="Maharashtra"),
    ]
    db.add_all(schools)
    db.commit()

    # ─── Demo Users ──────────────────────────────────────
    demo_students = [
        User(email="arjun@demo.com", hashed_password=hash_password("demo123"), full_name="Arjun Sharma", role=UserRole.STUDENT, school_id=1, class_grade=8, city="Pune", eco_points=450, level=4, streak_days=12),
        User(email="priya@demo.com", hashed_password=hash_password("demo123"), full_name="Priya Deshmukh", role=UserRole.STUDENT, school_id=1, class_grade=9, city="Pune", eco_points=380, level=3, streak_days=8),
        User(email="rohan@demo.com", hashed_password=hash_password("demo123"), full_name="Rohan Patil", role=UserRole.STUDENT, school_id=2, class_grade=7, city="Mumbai", eco_points=620, level=5, streak_days=22),
        User(email="sneha@demo.com", hashed_password=hash_password("demo123"), full_name="Sneha Iyer", role=UserRole.STUDENT, school_id=3, class_grade=10, city="Bangalore", eco_points=290, level=3, streak_days=5),
        User(email="aarav@demo.com", hashed_password=hash_password("demo123"), full_name="Aarav Kulkarni", role=UserRole.STUDENT, school_id=1, class_grade=8, city="Pune", eco_points=510, level=4, streak_days=15),
        User(email="ananya@demo.com", hashed_password=hash_password("demo123"), full_name="Ananya Joshi", role=UserRole.STUDENT, school_id=5, class_grade=6, city="Pune", eco_points=180, level=2, streak_days=3),
        User(email="vikram@demo.com", hashed_password=hash_password("demo123"), full_name="Vikram Singh", role=UserRole.STUDENT, school_id=4, class_grade=11, city="Delhi", eco_points=750, level=5, streak_days=30),
        User(email="meera@demo.com", hashed_password=hash_password("demo123"), full_name="Meera Nair", role=UserRole.STUDENT, school_id=2, class_grade=9, city="Mumbai", eco_points=340, level=3, streak_days=7),
    ]

    demo_ngos = [
        User(email="ngo@greenearth.org", hashed_password=hash_password("ngo123"), full_name="Green Earth Foundation", role=UserRole.NGO, organization_name="Green Earth Foundation", city="Pune"),
        User(email="ngo@cleanmumbai.org", hashed_password=hash_password("ngo123"), full_name="Clean Mumbai Initiative", role=UserRole.NGO, organization_name="Clean Mumbai Initiative", city="Mumbai"),
        User(email="ngo@sahyadriwatch.org", hashed_password=hash_password("ngo123"), full_name="Sahyadri Nature Watch", role=UserRole.NGO, organization_name="Sahyadri Nature Watch", city="Pune"),
    ]

    demo_admin = User(
        email="admin@ecoverse.in", hashed_password=hash_password("admin123"),
        full_name="EcoVerse Admin", role=UserRole.ADMIN,
    )

    db.add_all(demo_students + demo_ngos + [demo_admin])
    db.commit()

    # ─── Lessons (NEP 2020 Aligned) ──────────────────────
    lessons = [
        Lesson(
            title="Understanding Our Environment",
            description="Introduction to the natural environment, ecosystems, and why we need to protect them.",
            content="""# Understanding Our Environment\n\nOur environment includes everything around us — the air we breathe, the water we drink, the soil that grows our food, and all living beings.\n\n## What is an Ecosystem?\nAn ecosystem is a community of living organisms interacting with their non-living environment. Examples include forests, rivers, deserts, and even your school garden!\n\n## Key Concepts\n- **Biotic factors**: Living things (plants, animals, microorganisms)\n- **Abiotic factors**: Non-living things (sunlight, water, temperature, soil)\n- **Food chains**: How energy flows from one organism to another\n- **Biodiversity**: The variety of life in a particular habitat\n\n## Why Does It Matter?\nEvery action we take affects the environment. When we cut trees, pollute water, or waste resources, we disrupt ecosystems that took millions of years to develop.\n\n## Checklist\n- [ ] Read about biotic and abiotic factors\n- [ ] Identify 5 ecosystems near your home\n- [ ] Watch the video on Indian biodiversity\n- [ ] Draw a food chain from your local environment""",
            class_grade=6,
            subject="Environmental Science",
            topic="Ecosystems",
            order_index=1,
            youtube_url="https://www.youtube.com/watch?v=GlLzSmhRhYQ",
            points_reward=5,
        ),
        Lesson(
            title="Water: The Elixir of Life",
            description="Learn about water conservation, water cycles, and India's water challenges.",
            content="""# Water: The Elixir of Life\n\nWater covers 71% of Earth's surface, but only 2.5% is freshwater — and most of that is locked in glaciers!\n\n## The Water Cycle\nThe water cycle (hydrological cycle) describes how water moves through our planet:\n1. **Evaporation**: Sun heats water in oceans, rivers, and lakes\n2. **Condensation**: Water vapor cools and forms clouds\n3. **Precipitation**: Water falls as rain, snow, or hail\n4. **Collection**: Water gathers in rivers, lakes, and underground\n\n## India's Water Crisis\n- India has 18% of the world's population but only 4% of its freshwater\n- Over 600 million Indians face extreme water stress\n- Rivers like Yamuna and Ganga face severe pollution\n\n## What Can We Do?\n- Fix leaking taps (saves 20 liters/day)\n- Use the Grey-Water method: reuse vegetable wash water for plants\n- Rainwater harvesting at home and school\n- Shorter showers (every minute saves 10 liters)\n\n## Checklist\n- [ ] Learn the water cycle stages\n- [ ] Calculate your daily water usage\n- [ ] Try the Grey-Water challenge\n- [ ] Watch a video on rainwater harvesting""",
            class_grade=7,
            subject="Environmental Science",
            topic="Water Conservation",
            order_index=2,
            youtube_url="https://www.youtube.com/watch?v=al-do-HGuIk",
            points_reward=5,
        ),
        Lesson(
            title="Air Pollution & Clean Air",
            description="Understanding air quality, pollutants, and natural air purification methods.",
            content="""# Air Pollution & Clean Air\n\nAir pollution is the contamination of air by harmful substances. India has some of the most polluted cities in the world.\n\n## Major Air Pollutants\n- **PM2.5 & PM10**: Tiny particles that enter our lungs\n- **Carbon Monoxide (CO)**: From vehicle exhausts\n- **Sulphur Dioxide (SO₂)**: From burning fossil fuels\n- **Nitrogen Oxides (NOx)**: From factories and vehicles\n- **Ozone (O₃)**: Ground-level ozone is harmful\n\n## Natural Air Purifiers 🪴\nThese plants can clean the air inside your home:\n- **Snake Plant (Sansevieria)**: Converts CO₂ to O₂ at night\n- **Money Plant (Pothos)**: Removes formaldehyde\n- **Aloe Vera**: Cleans benzene and formaldehyde\n- **Spider Plant**: Removes carbon monoxide\n\n## AQI (Air Quality Index)\nAQI tells us how clean or polluted the air is:\n- 0-50: Good 🟢\n- 51-100: Moderate 🟡\n- 101-200: Unhealthy for sensitive groups 🟠\n- 200+: Very unhealthy 🔴\n\n## Checklist\n- [ ] Learn about the 5 major pollutants\n- [ ] Check today's AQI for your city\n- [ ] Grow a natural air purifier plant\n- [ ] Watch the video on air pollution in India""",
            class_grade=8,
            subject="Environmental Science",
            topic="Air Quality",
            order_index=3,
            youtube_url="https://www.youtube.com/watch?v=e6rglsLy1Ys",
            points_reward=5,
        ),
        Lesson(
            title="Waste Management: Reduce, Reuse, Recycle",
            description="Understanding waste types, segregation, composting, and circular economy.",
            content="""# Waste Management: Reduce, Reuse, Recycle\n\nIndia generates over 62 million tonnes of waste annually. Only 20% is properly processed!\n\n## Types of Waste\n- **Biodegradable (Wet)**: Food scraps, garden waste, paper\n- **Non-biodegradable (Dry)**: Plastic, glass, metal, electronics\n- **Hazardous**: Batteries, chemicals, medical waste\n\n## The 5R Framework\n1. **Refuse**: Say no to single-use plastics\n2. **Reduce**: Buy only what you need\n3. **Reuse**: Give items a second life\n4. **Recycle**: Convert waste into new materials\n5. **Rot**: Compost organic waste\n\n## Composting at Home\nYou can make compost from kitchen waste:\n1. Collect fruit peels, vegetable scraps, tea leaves\n2. Layer with dry leaves and soil\n3. Keep moist and turn every week\n4. Ready in 2-3 months!\n\n## Eco-friendly Festivals\n- Use Shadu Mati (clay) for Ganpati idols\n- Make natural Holi colors from flowers and turmeric\n- Replace plastic decorations with paper/cloth\n\n## Checklist\n- [ ] Learn to segregate waste at home\n- [ ] Start a mini compost project\n- [ ] Identify 5 items you can reuse\n- [ ] Watch the video on waste management""",
            class_grade=8,
            subject="Environmental Science",
            topic="Waste Management",
            order_index=4,
            youtube_url="https://www.youtube.com/watch?v=OasbYWF4_S8",
            points_reward=5,
        ),
        Lesson(
            title="Climate Change and Global Warming",
            description="Understanding greenhouse effect, carbon footprint, and India's climate commitments.",
            content="""# Climate Change and Global Warming\n\nClimate change is the long-term shift in global temperatures and weather patterns. Human activities have been the main driver since the 1800s.\n\n## The Greenhouse Effect\n- Sun's energy enters Earth's atmosphere\n- Earth absorbs some and reflects the rest\n- Greenhouse gases trap reflected heat\n- This keeps Earth warm (natural phenomenon)\n- But excess greenhouse gases cause overheating!\n\n## Key Greenhouse Gases\n- **CO₂** (Carbon Dioxide): Burning fossil fuels\n- **CH₄** (Methane): Livestock, rice paddies, landfills\n- **N₂O** (Nitrous Oxide): Agriculture, industry\n- **CFCs**: Air conditioners, refrigerators (older models)\n\n## Impact on India\n- Rising sea levels threaten Mumbai, Chennai, Kolkata\n- Erratic monsoons affect agriculture\n- Himalayan glaciers melting\n- More frequent heat waves and cyclones\n\n## Your Carbon Footprint\nYour carbon footprint is the total greenhouse gases you produce:\n- Transport (car, bus, plane)\n- Electricity usage\n- Food choices (meat vs. vegetarian)\n- Shopping habits\n\n## Checklist\n- [ ] Understand the greenhouse effect\n- [ ] Calculate your carbon footprint\n- [ ] List 5 ways to reduce emissions\n- [ ] Watch the video on climate change in India""",
            class_grade=9,
            subject="Environmental Science",
            topic="Climate Change",
            order_index=5,
            youtube_url="https://www.youtube.com/watch?v=G4H1N_yXBiA",
            points_reward=5,
        ),
        Lesson(
            title="Biodiversity and Conservation",
            description="India's rich biodiversity, endangered species, and conservation efforts.",
            content="""# Biodiversity and Conservation\n\nIndia is one of the 17 mega-diverse countries, home to 8% of all recorded species!\n\n## India's Biodiversity Hotspots\n1. **Western Ghats**: Nilgiri Tahr, Lion-tailed Macaque\n2. **Eastern Himalayas**: Red Panda, Snow Leopard\n3. **Indo-Burma Region**: Hoolock Gibbon\n4. **Sundaland**: Nicobar Islands species\n\n## Endangered Indian Species\n- 🐅 Bengal Tiger (Project Tiger since 1973)\n- 🦁 Asiatic Lion (Gir Forest, Gujarat)\n- 🦏 Indian One-Horned Rhino (Kaziranga)\n- 🐘 Indian Elephant\n- 🦅 Great Indian Bustard\n\n## Conservation Methods\n- **In-situ**: National Parks, Sanctuaries, Biosphere Reserves\n- **Ex-situ**: Zoos, Botanical Gardens, Seed Banks\n- **Community Conservation**: Sacred Groves, Joint Forest Management\n\n## What You Can Do\n- Plant native trees and shrubs\n- Avoid products from endangered species\n- Support local conservation NGOs\n- Spread awareness about biodiversity\n\n## Checklist\n- [ ] Learn about India's biodiversity hotspots\n- [ ] Research one endangered Indian species\n- [ ] Visit a nearby national park/sanctuary\n- [ ] Watch the video on wildlife conservation""",
            class_grade=9,
            subject="Environmental Science",
            topic="Biodiversity",
            order_index=6,
            youtube_url="https://www.youtube.com/watch?v=GK_vRtHJZu4",
            points_reward=5,
        ),
    ]
    db.add_all(lessons)
    db.commit()

    # ─── Quizzes ─────────────────────────────────────────
    quiz_data = [
        {
            "lesson_id": 1, "title": "Ecosystems Quiz", "description": "Test your knowledge about ecosystems!",
            "questions": [
                ("What are living components of an ecosystem called?", "Biotic factors", "Abiotic factors", "Geological factors", "Chemical factors", "a", "Biotic means 'related to life'. Plants, animals, bacteria are biotic factors."),
                ("Which of these is an abiotic factor?", "Trees", "Fish", "Sunlight", "Bacteria", "c", "Sunlight is non-living, hence an abiotic factor."),
                ("What is biodiversity?", "A type of pollution", "Variety of life in an area", "A weather pattern", "A rock formation", "b", "Biodiversity refers to the variety of living organisms in a habitat."),
                ("In a food chain, plants are called?", "Consumers", "Decomposers", "Producers", "Predators", "c", "Plants produce their own food through photosynthesis."),
                ("Which is the largest ecosystem on Earth?", "Forest", "Desert", "Ocean", "Grassland", "c", "Oceans cover 71% of Earth's surface making them the largest ecosystem."),
            ]
        },
        {
            "lesson_id": 2, "title": "Water Conservation Quiz", "description": "How well do you know about water?",
            "questions": [
                ("What percentage of Earth's water is freshwater?", "71%", "2.5%", "50%", "10%", "b", "Only 2.5% of Earth's water is freshwater."),
                ("Which step of the water cycle involves clouds forming?", "Evaporation", "Precipitation", "Condensation", "Collection", "c", "Condensation is when water vapor cools and forms clouds."),
                ("How much water does fixing a leaking tap save daily?", "5 liters", "20 liters", "50 liters", "100 liters", "b", "A typical leaking tap wastes about 20 liters per day."),
                ("What is grey-water?", "Polluted river water", "Reused household water", "Rainwater", "Sea water", "b", "Grey-water is gently used water from sinks, showers, and washing."),
                ("India has what percentage of the world's freshwater?", "18%", "10%", "4%", "25%", "c", "India has 18% of world's population but only 4% of freshwater."),
            ]
        },
        {
            "lesson_id": 3, "title": "Air Quality Quiz", "description": "Test your knowledge on air pollution!",
            "questions": [
                ("What does AQI stand for?", "Air Quality Indicator", "Air Quality Index", "Atmosphere Quality Index", "Air Quantity Index", "b", "AQI stands for Air Quality Index."),
                ("Which plant converts CO₂ to O₂ at night?", "Money Plant", "Aloe Vera", "Snake Plant", "Spider Plant", "c", "Snake Plant (Sansevieria) uniquely performs nighttime photosynthesis."),
                ("PM2.5 refers to particles smaller than?", "2.5 cm", "2.5 mm", "2.5 micrometers", "2.5 nanometers", "c", "PM2.5 refers to particles smaller than 2.5 micrometers in diameter."),
                ("AQI of 0-50 is considered?", "Hazardous", "Moderate", "Good", "Poor", "c", "AQI 0-50 indicates good air quality."),
                ("Which gas is emitted most from vehicle exhausts?", "Oxygen", "Carbon Monoxide", "Nitrogen", "Hydrogen", "b", "Carbon Monoxide (CO) is a major pollutant from vehicle exhausts."),
            ]
        },
        {
            "lesson_id": 4, "title": "Waste Management Quiz", "description": "Are you a waste management expert?",
            "questions": [
                ("How much waste does India generate annually?", "10 million tonnes", "62 million tonnes", "100 million tonnes", "30 million tonnes", "b", "India generates over 62 million tonnes of waste annually."),
                ("Which of these is biodegradable?", "Plastic bottle", "Glass jar", "Banana peel", "Aluminium can", "c", "Banana peel is biodegradable — it decomposes naturally."),
                ("What does the 'R' in 5R framework NOT include?", "Refuse", "Recycle", "Replace", "Rot", "c", "The 5Rs are: Refuse, Reduce, Reuse, Recycle, Rot."),
                ("Shadu Mati is used for making eco-friendly?", "Bags", "Ganpati idols", "Plates", "Bottles", "b", "Shadu Mati (natural clay) is used for eco-friendly Ganpati idols."),
                ("How long does home composting take?", "1 week", "2-3 months", "1 year", "2 days", "b", "Home composting typically takes 2-3 months."),
            ]
        },
        {
            "lesson_id": 5, "title": "Climate Change Quiz", "description": "Test your climate change knowledge!",
            "questions": [
                ("Which gas is the primary driver of global warming?", "Oxygen", "Nitrogen", "Carbon Dioxide", "Hydrogen", "c", "CO₂ from burning fossil fuels is the primary driver."),
                ("What is your carbon footprint?", "Size of your shoes", "Total greenhouse gases you produce", "Carbon in your body", "Footprint made of charcoal", "b", "Carbon footprint = total greenhouse gases produced by your activities."),
                ("Which Indian city is most threatened by rising sea levels?", "Delhi", "Jaipur", "Mumbai", "Bhopal", "c", "Mumbai is at high risk from rising sea levels."),
                ("Methane comes from which source?", "Solar panels", "Livestock and rice paddies", "Wind turbines", "Bicycles", "b", "Livestock and rice paddies are major sources of methane."),
                ("CFC stands for?", "Carbon Fluoride Compound", "Chlorofluorocarbon", "Chemical Formula Carbon", "Clean Fuel Cell", "b", "CFC stands for Chlorofluorocarbon."),
            ]
        },
        {
            "lesson_id": 6, "title": "Biodiversity Quiz", "description": "How well do you know India's wildlife?",
            "questions": [
                ("How many mega-diverse countries are there?", "5", "10", "17", "25", "c", "There are 17 mega-diverse countries in the world."),
                ("Where is the Asiatic Lion found?", "Ranthambore", "Gir Forest", "Kaziranga", "Sundarbans", "b", "Asiatic Lions are found only in Gir Forest, Gujarat."),
                ("Project Tiger was started in which year?", "1950", "1973", "1990", "2000", "b", "Project Tiger was launched in 1973 by the Indian government."),
                ("Which is a biodiversity hotspot in India?", "Thar Desert", "Western Ghats", "Gangetic Plains", "Deccan Plateau", "b", "Western Ghats is one of India's biodiversity hotspots."),
                ("Sacred Groves are an example of?", "Ex-situ conservation", "Community conservation", "Zoo management", "Deforestation", "b", "Sacred Groves are community-based conservation areas."),
            ]
        },
    ]

    for qd in quiz_data:
        quiz = Quiz(
            lesson_id=qd["lesson_id"],
            title=qd["title"],
            description=qd["description"],
            points_reward=10,
        )
        db.add(quiz)
        db.commit()

        for idx, (q, a, b, c, d, correct, expl) in enumerate(qd["questions"]):
            question = QuizQuestion(
                quiz_id=quiz.id,
                question_text=q,
                option_a=a,
                option_b=b,
                option_c=c,
                option_d=d,
                correct_option=correct,
                explanation=expl,
                order_index=idx,
            )
            db.add(question)

    db.commit()

    # ─── Eco-Challenge Tasks ─────────────────────────────
    tasks = [
        Task(
            title="Natural Holi Colors",
            description="Make chemical-free Holi colors using dry flowers, turmeric, beetroot, and other natural ingredients. Share the joy of a green Holi!",
            instructions="1. Collect dry marigold flowers, turmeric powder, beetroot, and spinach leaves\n2. Sun-dry the flowers for 2 days\n3. Grind dried flowers into fine powder for yellow/orange\n4. Boil beetroot and strain for pink/red\n5. Blend spinach leaves and strain for green\n6. Mix with rice flour or corn starch for volume\n7. Package in recycled containers\n8. Take a photo of your natural colors!",
            materials_needed=["Dry marigold flowers", "Turmeric powder", "Beetroot", "Spinach leaves", "Rice flour", "Recycled containers"],
            category=TaskCategory.ECO_CHALLENGE,
            difficulty=TaskDifficulty.MEDIUM,
            base_points=50,
            emoji_icon="🎨",
            is_monthly=True,
        ),
        Task(
            title="Seed Ball Making",
            description="Create seed balls using clay, compost, and native seeds. These biodegradable bombs can be thrown into barren lands to grow plants!",
            instructions="1. Collect native seeds (neem, banyan, peepal, or wildflower seeds)\n2. Mix red clay soil, compost, and cow dung (2:1:1 ratio)\n3. Add water to make a thick dough\n4. Place 2-3 seeds in each ball\n5. Roll into small balls (golf-ball size)\n6. Dry in shade for 2-3 days\n7. Throw them into empty plots or barren patches\n8. Photograph the process and the seed balls!",
            materials_needed=["Native plant seeds", "Red clay soil", "Compost or vermicompost", "Water", "Cow dung (optional)"],
            category=TaskCategory.ECO_CHALLENGE,
            difficulty=TaskDifficulty.MEDIUM,
            base_points=40,
            emoji_icon="🌱",
            is_monthly=True,
        ),
        Task(
            title="Grey-Water Challenge",
            description="Save water by reusing leftover water from washing vegetables and rice to water your home plants. Track your savings for a week!",
            instructions="1. Place a bucket in your kitchen sink\n2. Collect water used for washing vegetables, rice, and dal\n3. Let the water cool if it was used for boiling\n4. Use this grey-water to water home plants daily\n5. Keep a daily log: Date, Amount (approx. liters), Plants watered\n6. Calculate total water saved in 7 days\n7. Take a photo of your setup and daily log!",
            materials_needed=["A clean bucket", "Home plants", "Notebook for tracking", "Measuring cup (optional)"],
            category=TaskCategory.ECO_CHALLENGE,
            difficulty=TaskDifficulty.EASY,
            base_points=30,
            emoji_icon="💧",
            is_monthly=True,
        ),
        Task(
            title="Natural Air Purifier Garden",
            description="Grow Snake Plants or Money Plants in recycled plastic bottles. Create a mini air-purifying garden in your room!",
            instructions="1. Collect 3-5 used plastic bottles (500ml or 1L)\n2. Cut bottles in half — keep the bottom part\n3. Poke drainage holes in the bottom\n4. Fill with garden soil mixed with compost\n5. Plant Snake Plant, Money Plant, or Spider Plant cuttings\n6. Decorate bottles with eco-friendly paint or jute rope\n7. Place near windows for sunlight\n8. Photograph your mini recycled garden!",
            materials_needed=["Used plastic bottles (3-5)", "Garden soil", "Compost", "Snake Plant/Money Plant cuttings", "Jute rope or eco-paint (optional)"],
            category=TaskCategory.ECO_CHALLENGE,
            difficulty=TaskDifficulty.EASY,
            base_points=45,
            emoji_icon="🪴",
            is_monthly=True,
        ),
        Task(
            title="Eco-Friendly Ganpati",
            description="Make your own Ganpati idol from Shadu Mati (natural clay) or degradable materials instead of Plaster of Paris (PoP).",
            instructions="1. Get Shadu Mati (natural clay) from a pottery shop\n2. Soak the clay in water for a few hours\n3. Knead the clay until soft and pliable\n4. Shape your Ganpati idol (simple is fine!)\n5. Let it air-dry for 2-3 days\n6. Paint with natural colors (turmeric, kumkum, etc.)\n7. This idol will dissolve in water without pollution!\n8. Photograph your eco-Ganpati and the visarjan process",
            materials_needed=["Shadu Mati (natural clay)", "Natural colors (turmeric, kumkum)", "Water", "Sculpting tools (toothpicks work)"],
            category=TaskCategory.ECO_CHALLENGE,
            difficulty=TaskDifficulty.HARD,
            base_points=60,
            emoji_icon="🎋",
            is_monthly=True,
        ),
        Task(
            title="Fort Cleanup Drive — Shivaji Maharaj Jayanti",
            description="Join a fort cleanup drive on Shivaji Maharaj Jayanti! Clean trails, collect trash, and protect Maharashtra's heritage forts.",
            instructions="1. Register with the organizing NGO for the cleanup drive\n2. Arrive at the designated fort on the event date\n3. Carry your own water bottle and bags\n4. Collect litter in designated bags (separate recyclable and non-recyclable)\n5. Follow safety instructions from coordinators\n6. Take before-and-after photos of your cleanup area\n7. Upload photos for verification",
            materials_needed=["Reusable water bottle", "Gloves", "Sturdy shoes/trekking sandals", "Trash bags (will be provided)"],
            category=TaskCategory.NGO_EVENT,
            difficulty=TaskDifficulty.HARD,
            base_points=80,
            emoji_icon="🏔️",
            ngo_id=3,  # Sahyadri Nature Watch
            city="Pune",
            location="Sinhagad Fort, Pune",
            event_date=datetime(2026, 2, 19, 7, 0, tzinfo=timezone.utc),
            is_monthly=False,
        ),
        Task(
            title="Mutha River Cleanup",
            description="Help clean the Mutha River banks! Remove plastic waste and plant native riverside vegetation.",
            instructions="1. Meet at the designated location along Mutha River\n2. Wear old clothes and water-proof sandals\n3. Use provided trash pickers and bags\n4. Focus on removing plastic and non-biodegradable waste\n5. Help plant native grass and shrubs on the banks\n6. Photograph the cleanup progress\n7. Upload for NGO verification",
            materials_needed=["Old clothes", "Waterproof sandals", "Sunscreen", "Hat"],
            category=TaskCategory.NGO_EVENT,
            difficulty=TaskDifficulty.MEDIUM,
            base_points=70,
            emoji_icon="🏞️",
            ngo_id=1,  # Green Earth Foundation
            city="Pune",
            location="Mutha River Bank, Deccan Gymkhana, Pune",
            event_date=datetime(2026, 3, 22, 7, 0, tzinfo=timezone.utc),
            is_monthly=False,
        ),
        Task(
            title="Versova Beach Cleanup",
            description="Join Mumbai's famous beach cleanup! Help remove tons of trash from Versova Beach and make it beautiful again.",
            instructions="1. Arrive at Versova Beach by 7 AM on event day\n2. Register at the volunteer tent\n3. Collect provided gloves and trash bags\n4. Focus on picking up plastic, glass, and debris\n5. Sort collected trash for recycling\n6. Take before-and-after photos\n7. Upload for verification",
            materials_needed=["Comfortable shoes", "Water bottle", "Sunscreen", "Enthusiasm!"],
            category=TaskCategory.NGO_EVENT,
            difficulty=TaskDifficulty.MEDIUM,
            base_points=70,
            emoji_icon="🏖️",
            ngo_id=2,  # Clean Mumbai Initiative
            city="Mumbai",
            location="Versova Beach, Andheri West, Mumbai",
            event_date=datetime(2026, 4, 22, 7, 0, tzinfo=timezone.utc),
            is_monthly=False,
        ),
    ]
    db.add_all(tasks)
    db.commit()

    # ─── Badges ──────────────────────────────────────────
    badges = [
        Badge(name="Eco Starter", description="Begin your eco-journey!", icon="🌿", category="general", requirement_type="points", requirement_value=10),
        Badge(name="Green Learner", description="Complete your first lesson", icon="📖", category="learning", requirement_type="lessons", requirement_value=1),
        Badge(name="Quiz Whiz", description="Complete 3 quizzes", icon="🧠", category="quiz", requirement_type="quizzes", requirement_value=3),
        Badge(name="Eco Warrior", description="Earn 100 eco-points", icon="⚔️", category="general", requirement_type="points", requirement_value=100),
        Badge(name="Task Master", description="Complete 5 eco-challenges", icon="🎯", category="tasks", requirement_type="tasks", requirement_value=5),
        Badge(name="NGO Certified", description="Get your first NGO verification", icon="✅", category="ngo", requirement_type="ngo_verified", requirement_value=1),
        Badge(name="Streak Keeper", description="Maintain a 7-day streak", icon="🔥", category="streak", requirement_type="streak", requirement_value=7),
        Badge(name="Nature Guardian", description="Earn 500 eco-points", icon="🛡️", category="general", requirement_type="points", requirement_value=500),
        Badge(name="Planet Protector", description="Earn 1000 eco-points", icon="🌍", category="general", requirement_type="points", requirement_value=1000),
        Badge(name="Community Champion", description="Get 5 NGO verifications", icon="🏆", category="ngo", requirement_type="ngo_verified", requirement_value=5),
        Badge(name="Knowledge Master", description="Complete 10 lessons", icon="🎓", category="learning", requirement_type="lessons", requirement_value=10),
        Badge(name="Monthly Warrior", description="Complete a 30-day streak", icon="💎", category="streak", requirement_type="streak", requirement_value=30),
    ]
    db.add_all(badges)
    db.commit()

    print("✅ Database seeded successfully!")
    print(f"   📚 {len(lessons)} lessons")
    print(f"   ❓ {len(quiz_data)} quizzes with {sum(len(q['questions']) for q in quiz_data)} questions")
    print(f"   🌱 {len(tasks)} eco-challenges & NGO events")
    print(f"   🏅 {len(badges)} badges")
    print(f"   🏫 {len(schools)} schools")
    print(f"   👨‍🎓 {len(demo_students)} demo students")
    print(f"   🏢 {len(demo_ngos)} demo NGOs")
    print(f"\n   Demo login: arjun@demo.com / demo123 (student)")
    print(f"   Demo login: ngo@greenearth.org / ngo123 (NGO)")
    print(f"   Demo login: admin@ecoverse.in / admin123 (admin)")
