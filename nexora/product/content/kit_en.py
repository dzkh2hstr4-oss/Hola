# -*- coding: utf-8 -*-
"""NEXORA GROWTH KIT — English content.
All examples are FICTIONAL (Aurora Café, Lumen Studio, Arce Clinic, Nodo Workshop)."""

LANG = "en"

SHEETS = {
    "start": "Start",
    "calendar": "01 Calendar",
    "ideas": "01 Ideas",
    "scripts": "01 Scripts",
    "posts": "01 Post templates",
    "campaigns": "02 Campaigns",
    "results": "02 Results",
    "leads": "03 Leads",
    "messages": "04 Messages",
    "icp": "05 Ideal customer",
    "offer": "05 Offer",
    "metrics": "06 Metrics",
    "dashboard": "06 Dashboard",
    "prompts": "Prompts",
    "lists": "Lists",
}

UI = {
    "title": "NEXORA GROWTH KIT",
    "slogan": "Work smarter. Grow faster.",
    "version": "Version 1.0 · English",
    "example_note": "Italic rows with a lilac background are FICTIONAL EXAMPLES. Read them to see how to fill in the template, then delete them when you start.",
    "example_tag": "EXAMPLE",
    "demo_banner": "FREE DEMO VERSION · The full Growth Kit includes 14 sheets, 20 prompts and the manual.",
    "start_date": "Month start date:",
    "open_sheet": "Open",
    "your_answer": "Your answer",
    "example_col": "Fictional example (Aurora Café)",
    "question": "Question",
    "field": "Field",
}

LISTS = {
    "lead_status": ["New", "Contacted", "Meeting", "Proposal", "Won", "Lost", "On hold"],
    "won": "Won",
    "lost": "Lost",
    "sources": ["Instagram", "TikTok", "Facebook", "LinkedIn", "Google Business", "Website", "Email", "WhatsApp", "Referral", "Event", "Other"],
    "channels": ["Instagram", "TikTok", "Facebook", "LinkedIn", "YouTube", "Google Business", "Blog/Website", "Newsletter", "WhatsApp", "In store"],
    "formats": ["Image post", "Carousel", "Reel/Short video", "Story", "Live", "Article", "Email", "Text post"],
    "pillars": ["Educate", "Behind the scenes", "Social proof", "Offer", "Community"],
    "content_status": ["Idea", "Draft", "Scheduled", "Published"],
    "priority": ["High", "Medium", "Low"],
    "campaign_status": ["Planned", "Active", "Paused", "Finished"],
    "list_titles": ["Lead status", "Source", "Channel", "Format", "Pillar", "Content status", "Priority", "Campaign status"],
}

START = {
    "intro": "Your system to plan content, launch campaigns, track opportunities and measure results. Works in Excel, Google Sheets, LibreOffice and Numbers.",
    "how_title": "Getting started (day one, about 60–90 minutes)",
    "how": [
        "1. Read the manual (PDF included) or, at least, this sheet.",
        "2. Fill in “05 Ideal customer” and “05 Offer”. Everything else builds on them.",
        "3. Use prompts 01 and 02 to generate ideas and log them in “01 Ideas”.",
        "4. Plan the next 4 weeks in “01 Calendar”.",
        "5. Log all your current contacts in “03 Leads” with a next action and a date.",
        "6. Every Monday, enter last week’s numbers in “06 Metrics” and review “06 Dashboard”.",
    ],
    "index_title": "Sheet index",
    "index": [
        ("calendar", "30-day content calendar with channel, format, pillar, hook and CTA."),
        ("ideas", "Prioritised idea bank so you never start from scratch."),
        ("scripts", "Short-video scripts: hook, body, close and shots."),
        ("posts", "8 post templates ready to adapt."),
        ("campaigns", "Campaign planner: goal, audience, offer, channels, CTA and KPI."),
        ("results", "Results log by campaign and channel, with cost per enquiry."),
        ("leads", "Opportunity log: source, status, next action and follow-up."),
        ("messages", "16 templates for replies, follow-ups, sales emails and FAQs."),
        ("icp", "Ideal customer profile in 14 questions."),
        ("offer", "Value proposition, differentiation, offer design and sales messages."),
        ("metrics", "Weekly log: posts, visits, enquiries, opportunities and customers."),
        ("dashboard", "Automatically calculated indicators and charts."),
        ("prompts", "20 original prompts organised by module, with usage examples."),
    ],
    "routine_title": "30-minute weekly routine",
    "routine": [
        "Monday (10 min): update “06 Metrics” and review the Dashboard. Write down one decision for the week.",
        "Monday (10 min): review “03 Leads” sorted by follow-up date. Do overdue follow-ups today.",
        "Wednesday (10 min): prepare or schedule the rest of the week’s content from “01 Calendar”.",
    ],
    "legend_title": "Legend",
    "legend": [
        "White cells: fill these in.",
        "Italic lilac rows: fictional examples (delete them).",
        "Grey cells: automatic formulas, don’t overwrite them.",
        "Cells with a drop-down arrow: pick an option from the list.",
    ],
    "license": "Licence: use in your own business. Reselling or redistributing this file is not permitted. © NEXORA AI.",
    "ai_note": "Prompts are aids: always review AI output before publishing, and never invent data, reviews or results.",
}

CALENDAR = {
    "headers": ["Date", "Channel", "Format", "Pillar", "Topic / idea", "Hook (first line)", "CTA", "Prompt used", "Status", "Link", "Notes"],
    "widths": [12, 16, 16, 16, 38, 38, 26, 12, 13, 22, 24],
    "examples": [
        ["Instagram", "Carousel", "Educate", "3 mistakes when choosing specialty coffee", "Does your coffee taste bitter? It might not be the coffee’s fault.", "Save this post", "P02", "Published", "", ""],
        ["TikTok", "Reel/Short video", "Behind the scenes", "How we make cold brew (12 hours in 30 s)", "This takes 12 hours. I’ll show you in 30 seconds.", "Follow for part 2", "P03", "Scheduled", "", ""],
        ["Google Business", "Image post", "Community", "New Saturday opening hours", "From this Saturday we open at 8:00.", "Get directions", "", "Draft", "", ""],
        ["Instagram", "Story", "Social proof", "Share a real customer mention (with permission)", "This made our day.", "Reply with your favourite coffee", "", "Idea", "", "Ask permission first"],
        ["Newsletter", "Email", "Offer", "5-coffee pass for remote workers", "Your morning office has sockets and great coffee.", "Book your table", "P13", "Idea", "", ""],
    ],
}

IDEAS = {
    "headers": ["Idea", "Pillar", "Format", "Channel", "Priority", "Status", "Notes"],
    "widths": [48, 18, 18, 18, 12, 13, 30],
    "examples": [
        ["What “light roast” means in 20 seconds", "Educate", "Reel/Short video", "TikTok", "High", "Idea", ""],
        ["A day behind the counter: 7:30 to 10:00", "Behind the scenes", "Story", "Instagram", "Medium", "Idea", ""],
        ["Myth or fact: does espresso have more caffeine?", "Educate", "Carousel", "Instagram", "High", "Draft", "Check the fact before posting"],
        ["Meet our local milk supplier", "Community", "Image post", "Instagram", "Medium", "Idea", ""],
        ["Guide: how to work 3 hours in a café politely", "Educate", "Article", "Blog/Website", "Low", "Idea", ""],
        ["Poll: which seasonal toast should we try?", "Community", "Story", "Instagram", "Medium", "Idea", ""],
    ],
}

SCRIPTS = {
    "headers": ["Title", "Length", "Hook (0–3 s)", "Body (3–25 s)", "Close & CTA", "On-screen text", "Shots / assets", "Status"],
    "widths": [28, 10, 34, 50, 30, 28, 30, 13],
    "examples": [
        ["Cold brew in 30 s", "30 s", "This takes 12 hours. I’ll show you in 30 seconds.", "Coarse grind shot → cold water → sped-up clock → filtering → glass with ice. Voice: why cold extraction is less bitter.", "Would you try it? See you on Saturday.", "12 h · cold water · less bitter", "Top-down shot, phone timelapse, ambient sound", "Scheduled"],
        ["3 home coffee mistakes", "45 s", "If you do this, your home coffee will never taste like the café’s.", "Mistake 1: grinding too early. Mistake 2: boiling water. Mistake 3: guessing quantities. Show each fix in 10 s.", "Save this and tell me which one you made.", "Mistake 1 / 2 / 3", "Hand close-ups, scale, thermometer", "Idea"],
        ["Base structure (template)", "15–60 s", "A problem or question your ideal customer recognises.", "Explain 1 idea, show 1 process or answer 1 question. New shot every 2–3 s.", "One clear action: save, comment, book, message.", "3–6 word key phrase", "What you need to film", "Idea"],
    ],
}

POSTS = {
    "headers": ["Template", "Use it to", "Structure", "Base text (fill in the [brackets])", "Best channel"],
    "widths": [24, 30, 34, 70, 18],
    "rows": [
        ["Common mistake", "Educate and show expertise", "Hook → mistake → why it happens → fix → CTA", "Most [type of customer] make this mistake with [topic]: [mistake].\nIt happens because [cause].\nWhat works better: [fix in 1–3 steps].\nHas it happened to you? Tell me in the comments.", "Instagram / LinkedIn"],
        ["3-step mini guide", "Deliver practical value", "Promise → step 1 → step 2 → step 3 → CTA", "How to [specific result] in 3 steps:\n1. [step]\n2. [step]\n3. [step]\nSave it for when you need it.", "Instagram carousel"],
        ["Frequent question", "Answer objections before they come up", "Real question → clear answer → nuance → CTA", "You often ask us: “[real question]”.\nShort answer: [answer].\nIt depends on [nuance].\nGot another question? Message us on [channel].", "Instagram / Google Business"],
        ["Behind the scenes", "Build trust by showing the process", "Context → process → human detail → CTA", "This is how we prepare [product/service] before it reaches you: [process].\nWhat almost nobody sees: [detail].\nWant to see more of this?", "Stories / TikTok"],
        ["Myth vs. fact", "Correct beliefs that block purchases", "Myth → fact → proof or explanation → CTA", "Myth: [common belief].\nFact: [explanation].\nThat’s why we [how you work].\nDid you know?", "Carousel / Reel"],
        ["Offer announcement", "Sell without pressure", "Who it’s for → what’s included → price → how to get it", "If you’re [ideal customer] and want [result], we’ve created [offer].\nIncludes: [items].\nPrice: [price].\nAvailable until [real date, if any]. Book at [link/channel].", "Instagram / Email"],
        ["Customer story (with permission)", "Real social proof", "Situation → what we did → real result → CTA", "[Name, with permission] came to us because [situation].\nWe [solution].\nResult: [real result, no exaggeration].\nSound familiar? Message us.", "Instagram / LinkedIn"],
        ["Ask the community", "Conversation and research", "Question → options → why you ask", "We’re thinking about [new thing]. Which do you prefer?\nA) [option]\nB) [option]\nWe’re reading: you decide.", "Stories / Facebook"],
    ],
}

CAMPAIGNS = {
    "headers": ["Campaign", "Goal (measurable)", "Target audience", "Offer", "Key message", "Channels", "Call to action", "Start", "End", "Budget (€)", "Owner", "Status", "Main KPI", "KPI target"],
    "widths": [24, 34, 30, 30, 34, 26, 24, 12, 12, 13, 14, 13, 20, 10],
    "examples": [
        ["Autumn breakfasts", "Get 40 weekday breakfast bookings in 4 weeks", "Local remote workers, aged 25–45", "Coffee + seasonal toast at a fixed price", "Your morning office: great coffee, sockets and quiet", "Instagram, Google Business, in-store poster", "Book your table on WhatsApp", "2026-10-01", "2026-10-28", 30, "Ana", "Finished", "Bookings", 40],
        ["5-coffee pass", "Sell 25 passes in one month", "Regular customers", "5 coffees for the price of 4", "Save on your everyday coffee", "In store, newsletter", "Ask for your pass at the counter", "2026-11-01", "2026-11-30", 0, "Ana", "Active", "Passes sold", 25],
    ],
}

RESULTS = {
    "headers": ["Campaign", "Date / week", "Channel", "Reach / impressions", "Clicks / visits", "Enquiries", "Sales", "Revenue (€)", "Cost (€)", "Cost per enquiry (€)", "Learning"],
    "widths": [24, 14, 18, 14, 14, 12, 10, 13, 11, 14, 44],
    "examples": [
        ["Autumn breakfasts", "2026-10-07", "Instagram", 1450, 96, 9, 6, 51, 0, "", "Carousels with a clear price get more messages."],
        ["Autumn breakfasts", "2026-10-07", "Google Business", 620, 41, 5, 4, 34, 0, "", "Toast photos work better than photos of the venue."],
        ["Autumn breakfasts", "2026-10-14", "In store", "", "", 7, 7, 60, 30, "", "Cost = poster printing."],
    ],
}

LEADS = {
    "headers": ["ID", "Date added", "Name", "Company", "Email / phone", "Source", "Interest / service", "Estimated value (€)", "Status", "Next action", "Follow-up date", "Days to follow-up", "Notes"],
    "widths": [7, 12, 18, 20, 24, 16, 26, 12, 13, 30, 13, 12, 34],
    "examples": [
        ["L001", "2026-01-08", "Marta G.", "", "marta@example.com", "Instagram", "Menu for a 20-person event", 380, "New", "Send events menu", "2026-01-12", "", "Asked about vegan options"],
        ["L002", "2026-01-05", "Luis P.", "North Coworking", "+34 600 000 000", "Website", "Coffee for weekly meetings", 220, "Proposal", "Call to confirm", "2026-01-14", "", "His partner decides"],
        ["L003", "2026-01-09", "Javier R.", "", "javier@example.com", "Referral", "Company breakfast catering", 540, "Contacted", "Send quote", "2026-01-15", "", "Referred by L002"],
        ["L004", "2025-12-15", "Elena M.", "Pixel Studio", "elena@example.com", "Google Business", "Passes for her team", 160, "Won", "Ask for a Google review", "2026-01-20", "", ""],
        ["L005", "2025-12-20", "Raúl T.", "", "raul@example.com", "TikTok", "Barista course", 90, "On hold", "Write when dates are set", "2026-02-01", "", "Interested for spring"],
    ],
}

MESSAGES = {
    "headers": ["Category", "Situation", "Channel", "Subject (if email)", "Message (personalise the [brackets])"],
    "widths": [20, 34, 14, 34, 90],
    "rows": [
        ["Customer reply", "First enquiry about price", "WhatsApp / DM", "", "Hi [name]! Thanks for reaching out. [Service] costs [price] and includes [what’s included]. To recommend the best option, could you tell me [key question]?"],
        ["Customer reply", "Customer asks for something you don’t offer", "Email / DM", "", "Hi [name], thanks for thinking of us. We don’t offer [request] right now, but we do offer [close alternative]. If that doesn’t fit, I’d recommend [resource or professional]. Thanks again!"],
        ["Customer reply", "Negative review or comment", "Google / social", "", "Hi [name], thank you for sharing your experience, and we’re sorry that [specific problem]. That’s not what we want to offer. Could you email us at [email] so we can understand what happened and find a solution?"],
        ["Customer reply", "Thank you for a purchase", "Email / WhatsApp", "Thank you for choosing [business]", "Hi [name], thank you for buying [product/service]. If you have any questions about [use/next step], just reply to this message. We’d love to hear how it goes."],
        ["Follow-up", "No reply after sending a quote (3 days)", "Email", "Your quote for [project]", "Hi [name], I’m checking in to see whether you had a chance to review the quote I sent on [day]. Happy to adjust [variable] if needed. Would a short call this week work for you?"],
        ["Follow-up", "Second follow-up (7 days)", "Email", "Shall we go ahead with [project]?", "Hi [name], I don’t want to fill your inbox, so this is my last message about [project]. If now isn’t a good time, no problem: just let me know and we’ll pick it up when it suits you."],
        ["Follow-up", "After a meeting", "Email", "Summary of our conversation", "Hi [name], thanks for your time today. Summary: 1) [need], 2) [proposal], 3) [next step] by [date]. Could you confirm I’ve understood correctly?"],
        ["Follow-up", "Customer who hasn’t bought in a while", "Email / WhatsApp", "It’s been a while", "Hi [name], we haven’t heard from you in a while and wanted to let you know that [real news]. If you fancy it, [specific invitation]. Best wishes!"],
        ["Sales email", "Introduction to a prospect (cold, B2B)", "Email", "[Specific benefit] for [company]", "Hi [name], I noticed [real observation about their company]. At [business] we help [type of customer] to [result] through [how]. Would a 15-minute conversation be useful to see if it fits? If now isn’t the time, no problem."],
        ["Sales email", "Launching an offer to your list", "Email", "New: [offer]", "Hi [name], we’ve put together [offer] for [type of customer] who want [result]. It includes [items] for [price]. You can book at [link]. Any questions, just reply to this email."],
        ["Sales email", "Asking a happy customer for a review", "Email / WhatsApp", "Could you spare 1 minute?", "Hi [name], we’re glad that [result or experience]. If you’re happy to, could you leave your honest opinion at [link]? It really helps others find us. Thank you!"],
        ["Sales email", "Asking for a referral", "Email / WhatsApp", "Do you know anyone?", "Hi [name], thank you for trusting us. If you know anyone who needs [service], we’d be happy to help them just as we helped you. They can reach us at [contact]."],
        ["FAQ answer", "How long does it take?", "Any", "", "Usually [timeframe] from [moment]. If you need it sooner, let us know and we’ll confirm whether it’s possible."],
        ["FAQ answer", "Do you offer discounts?", "Any", "", "Our prices are the same for everyone, to be fair to every customer. What we do have is [option: pass, bundle, seasonal offer], which may suit you."],
        ["FAQ answer", "How can I pay?", "Any", "", "You can pay by [methods]. We’ll send you an invoice or receipt by [channel]."],
        ["FAQ answer", "What if I’m not happy?", "Any", "", "Our policy is [real exchange/refund policy]. We want you to buy with peace of mind: tell us what worries you and we’ll sort it out."],
    ],
}

ICP = [
    ("Who are they? (job, approx. age, situation)", "Professional aged 25–45 working remotely near the café"),
    ("Where are they? (area, online/offline)", "City centre, less than a 10-minute walk away"),
    ("What do they want to achieve?", "A pleasant place to work for a few hours in the morning"),
    ("What problem or frustration do they have today?", "They get distracted at home; big cafés are noisy"),
    ("What have they tried, and why didn’t it work?", "Coworking: too expensive for 2 mornings a week"),
    ("What stops them from buying from you?", "Unsure whether it’s OK to stay for hours"),
    ("What criteria do they use to decide?", "Stable wifi, sockets, great coffee, quiet atmosphere"),
    ("Where do they look for information?", "Google Maps and Instagram"),
    ("What words do they use for their problem?", "“I need somewhere to focus”"),
    ("How much can they or do they usually spend?", "€5–9 per morning"),
    ("How often do they buy?", "2–3 times a week"),
    ("Who else influences the decision?", "Nobody: they decide alone"),
    ("What would make them recommend you?", "Feeling welcome and always finding a seat"),
    ("One-sentence summary", "Local remote worker looking for a quiet “morning office” with great coffee"),
]

OFFER = [
    ("VALUE PROPOSITION", None),
    ("We help… (ideal customer)", "local remote workers"),
    ("…to achieve… (result)", "productive mornings away from home"),
    ("…without… (problem you avoid)", "paying for coworking or fighting for a socket"),
    ("…thanks to… (how you do it)", "a signposted work zone, stable wifi and specialty coffee"),
    ("Final value proposition sentence", "Your morning office: specialty coffee, sockets and quiet, 10 minutes from home."),
    ("DIFFERENTIATION", None),
    ("Alternatives your customer has", "Working from home, coworking, chain cafés"),
    ("What you do better or differently", "A reserved quiet zone and staff who know you by name"),
    ("Real proof that backs it up", "12-seat zone with sockets (verifiable fact)"),
    ("What you are NOT (who it’s not for)", "Not a place for meetings with loud calls"),
    ("OFFER DESIGN", None),
    ("Offer name", "Productive Mornings Pass"),
    ("What’s included", "5 coffees + a seat in the quiet zone"),
    ("Price", "€18"),
    ("Extra or bonus (optional and real)", "Free water and filter coffee refills"),
    ("Guarantee or policy (real)", "Not convinced after the first use? We refund the unused part"),
    ("Real limit (if any)", "12 seats: booking recommended"),
    ("Call to action", "Book your seat on WhatsApp"),
    ("SALES MESSAGES", None),
    ("Short line (bio / header)", "Specialty coffee and your morning office in the city centre."),
    ("30-second pitch", "We’re Aurora Café, a specialty coffee shop with a quiet zone for remote work. If you work from home and need to focus, we have sockets, wifi and great coffee for less than a coworking space."),
    ("Social media message", "Working remotely and can’t focus at home? Come to our quiet zone: 12 seats with sockets and specialty coffee. Book on WhatsApp."),
    ("Email message", "Subject: Your morning office, 10 minutes away. Hi [name], we’ve created the Productive Mornings Pass…"),
]

METRICS = {
    "headers": ["Week (Monday)", "Posts", "Reach", "Visits (profile/web)", "Enquiries", "New opportunities", "New customers", "Revenue (€)", "Enquiry→customer rate", "Decision of the week"],
    "widths": [14, 13, 12, 14, 12, 14, 13, 13, 14, 44],
    "examples": [
        ["2026-01-05", 3, 1900, 180, 3, 2, 1, 120, "", "Repeat the common-mistakes carousel"],
        ["2026-01-12", 3, 2300, 210, 5, 3, 1, 95, "", "Try a behind-the-scenes video"],
        ["2026-01-19", 2, 1750, 190, 4, 2, 0, 0, "", "Reply to enquiries within 2 h"],
        ["2026-01-26", 4, 2600, 260, 6, 4, 2, 310, "", "Keep 3–4 posts a week"],
    ],
}

DASHBOARD = {
    "title": "Growth Dashboard",
    "subtitle": "Calculated automatically from “06 Metrics”, “03 Leads”, “02 Campaigns” and “02 Results”.",
    "kpis": [
        ("Posts", "posts"),
        ("Reach", "reach"),
        ("Visits", "visits"),
        ("Enquiries", "enquiries"),
        ("Opportunities (leads)", "leads"),
        ("New customers", "clients"),
        ("Revenue (€)", "revenue"),
        ("Enquiry → customer rate", "conv"),
        ("Overdue follow-ups", "overdue"),
        ("Value in proposals (€)", "pipeline"),
        ("Active campaigns", "active"),
        ("Cost per enquiry (€)", "cpe"),
    ],
    "by_status": "Leads by status",
    "by_source": "Leads by source",
    "chart_enquiries": "Enquiries and new customers per week",
    "status": "Status",
    "source": "Source",
    "count": "No.",
    "how_title": "How to read the dashboard",
    "how": [
        "Look at the 4-week trend, not a single day.",
        "Lots of visits but few enquiries: review your offer and call to action.",
        "Enquiries but few customers: review your follow-ups (module 04).",
        "Overdue follow-ups: clear them before creating more content.",
    ],
}

PROMPTS = [
    # 01 AI CONTENT STUDIO
    {"id": "P01", "module": "01 AI Content Studio", "title": "Content pillars",
     "when": "At the start, to decide what to talk about.",
     "prompt": "Act as a content strategist for small businesses. My business: [type of business] in [city/market]. My ideal customer: [summary from the Ideal customer sheet]. My main offer: [offer]. Suggest 5 content pillars. For each one: name, goal (educate, build trust, sell, community), 3 specific topics and the most suitable format. Do not invent data, figures or testimonials.",
     "example": "[type of business] = specialty coffee shop · [city] = Valencia · [offer] = Productive Mornings Pass"},
    {"id": "P02", "module": "01 AI Content Studio", "title": "30 post ideas",
     "when": "Every month, to fill the idea bank.",
     "prompt": "Using these content pillars: [pillars], generate 30 post ideas for [main channel] aimed at [ideal customer]. Split them: 12 educational, 8 behind-the-scenes, 5 community, 3 social proof (based only on real facts I will give you) and 2 offer. Return them in a table with: idea, pillar, format, first-line hook and call to action.",
     "example": "[main channel] = Instagram · [ideal customer] = local remote workers"},
    {"id": "P03", "module": "01 AI Content Studio", "title": "Short video script",
     "when": "Before filming a Reel, TikTok or Short.",
     "prompt": "Write a [length]-second vertical video script about [topic] for [ideal customer]. Structure: a hook in the first 3 seconds, a body with a single idea, and a close with this call to action: [CTA]. Include, second by second: what is said, what is shown (shot) and the on-screen text. Tone: [tone]. Plain language, no exaggeration.",
     "example": "[length] = 30 · [topic] = how we make cold brew · [tone] = warm and curious"},
    {"id": "P04", "module": "01 AI Content Studio", "title": "Repurpose one piece into 5 formats",
     "when": "When a piece of content performed well.",
     "prompt": "This content performed well: [paste the text or describe the video]. Adapt it into 5 formats: 1) 6-slide carousel, 2) 30 s video script, 3) story with a poll, 4) post for [second channel], 5) newsletter paragraph. Keep the core idea and adapt the tone to each format.",
     "example": "[second channel] = Google Business"},
    {"id": "P05", "module": "01 AI Content Studio", "title": "Post copy from a template",
     "when": "To write the final text of a post.",
     "prompt": "Write the copy for a [channel] post using the “[template name from the 01 Post templates sheet]” template. Topic: [topic]. Ideal customer: [ideal customer]. Real facts you may use: [facts]. Maximum [n] words. Give me 3 hook options to choose from. No artificial urgency or promises of results.",
     "example": "[template] = Myth vs. fact · [n] = 120"},
    # 02 CAMPAIGN BUILDER
    {"id": "P06", "module": "02 Campaign Builder", "title": "Full campaign plan",
     "when": "Before launching a promotion or product.",
     "prompt": "Act as the marketing lead of a small business with a limited budget (€[budget]). Design a [duration] campaign to achieve this goal: [measurable goal]. Ideal customer: [ideal customer]. Offer: [offer]. Include: key message, 3 prioritised channels (explain why), a weekly action calendar, call to action, main KPI and how to measure it in a spreadsheet.",
     "example": "[budget] = 30 · [duration] = 4 weeks · [goal] = 40 breakfast bookings"},
    {"id": "P07", "module": "02 Campaign Builder", "title": "Turn a wish into a measurable goal",
     "when": "When your goal is vague (“sell more”).",
     "prompt": "My goal is: [vague goal]. My current situation: [real current figures]. Turn it into 3 SMART goal options (specific, measurable, achievable, relevant and time-bound) for the next [period]. For each option, state what I should log every week to know whether I’m on track.",
     "example": "[vague goal] = more weekday customers · [current figures] = about 15 enquiries a month"},
    {"id": "P08", "module": "02 Campaign Builder", "title": "Campaign results analysis",
     "when": "When a campaign ends.",
     "prompt": "These are the results of my “[name]” campaign (copied from the 02 Results sheet): [paste the table]. Original goal: [goal]. Analyse: which channel worked best and why that might be, what didn’t work, 3 learnings and 3 specific changes for the next campaign. If the data is insufficient to conclude something, say so.",
     "example": "[name] = Autumn breakfasts"},
    # 03 LEAD TRACKER
    {"id": "P09", "module": "03 Lead Tracker", "title": "Prioritise opportunities",
     "when": "Every Monday, when reviewing leads.",
     "prompt": "These are my open leads (columns: name, source, interest, estimated value, status, days since last contact, notes): [paste the table, without sensitive data]. Rank them by priority for this week and explain the criteria. For the top 5, suggest the specific next action and a short message to send them.",
     "example": "Before pasting, replace emails and phone numbers with initials."},
    {"id": "P10", "module": "03 Lead Tracker", "title": "Qualifying questions",
     "when": "Before a call with a prospect.",
     "prompt": "I’m about to speak with a prospect interested in [service]. What I know: [context]. Prepare 8 open questions to understand their need, timeline, budget and who decides, in a natural, respectful tone. Add 2 signs that they are not a good fit for me.",
     "example": "[service] = company breakfast catering · [context] = team of 25 people"},
    {"id": "P11", "module": "03 Lead Tracker", "title": "Re-engage cold opportunities",
     "when": "With leads who haven’t replied for 30+ days.",
     "prompt": "I have [n] contacts who showed interest in [service] but stopped replying over 30 days ago. Write 3 different messages to reconnect without pressure: one that offers something useful, one with real news ([news]) and one that asks directly whether it’s still relevant. Maximum 60 words each.",
     "example": "[news] = new seasonal menu"},
    # 04 CLIENT COMMUNICATION
    {"id": "P12", "module": "04 Client Communication", "title": "Reply to a difficult message",
     "when": "Complaints, negative reviews or misunderstandings.",
     "prompt": "I received this message from a customer: “[message]”. Real context: [what happened]. Write a professional, empathetic, brief reply that acknowledges the problem without blaming anyone, offers a concrete solution ([possible solution]) and suggests continuing in a private channel. Give me one version for a public reply and one for a private reply.",
     "example": "[message] = 2-star review about a long wait on a Saturday"},
    {"id": "P13", "module": "04 Client Communication", "title": "Offer announcement email",
     "when": "To announce an offer to your customers or list.",
     "prompt": "Write an email for [type of recipient] presenting [offer]. Include: subject line (3 options), personalised greeting with [name], the problem it solves, what’s included, price, how to get it and a useful P.S. No fake urgency or exaggerated promises. Maximum 180 words.",
     "example": "[type of recipient] = regular customers · [offer] = Productive Mornings Pass, €18"},
    {"id": "P14", "module": "04 Client Communication", "title": "FAQ answers",
     "when": "To build your bank of quick replies.",
     "prompt": "These are the 10 questions my customers ask most: [list]. Real information about my business: [prices, timelines, policies]. Write a short (max. 50 words), friendly answer for each, ready to paste into WhatsApp or email. If information is missing to answer any of them, say so instead of making it up.",
     "example": "[list] = opening hours, bookings, gluten-free options, wifi, parking…"},
    {"id": "P15", "module": "04 Client Communication", "title": "Post-quote follow-up sequence",
     "when": "After sending a quote.",
     "prompt": "I sent a €[amount] quote for [service] to [type of customer] on [date]. Write a sequence of 3 follow-ups (day 3, day 7 and day 14) by [channel]. Each must add something different (an answered question, an example, an alternative option) and the last one should close kindly. Maximum 80 words each.",
     "example": "[amount] = 540 · [service] = breakfast catering · [channel] = email"},
    # 05 CUSTOMER & OFFER BUILDER
    {"id": "P16", "module": "05 Customer & Offer Builder", "title": "Ideal customer profile",
     "when": "At the start, or if you feel you talk “to everyone”.",
     "prompt": "Help me define my ideal customer. My business: [description]. My 3 best current customers have in common: [real traits]. Ask me the 14 questions of this profile one at a time and wait for my answer before moving on: who they are, where they are, what they want, their problem, what they’ve tried, what stops them, how they decide, where they look for information, the words they use, how much they spend, frequency, who influences them, what would make them recommend me, and a one-sentence summary.",
     "example": "Conversational prompt: answer each question and ask for the summary at the end."},
    {"id": "P17", "module": "05 Customer & Offer Builder", "title": "Value proposition and differentiation",
     "when": "After completing the ideal customer profile.",
     "prompt": "Using this ideal customer profile: [paste the profile] and the alternatives they have today: [competitors or alternatives], write 5 one-sentence value propositions with the formula “We help [customer] to [result] without [problem] thanks to [how]”. Then list 3 real, verifiable differences I should communicate. Don’t attribute qualities I haven’t confirmed.",
     "example": "[alternatives] = working from home, coworking, chain cafés"},
    {"id": "P18", "module": "05 Customer & Offer Builder", "title": "Offer design",
     "when": "To create a new bundle, pass or service.",
     "prompt": "I want to create an offer for [ideal customer] who wants [result]. My resources: [what I can offer], my rough price: €[range]. Propose 3 different offers (basic, recommended and complete) with: name, what’s included, suggested price and why, optional extra, a reasonable guarantee policy and call to action. Point out the risks of each one for my business.",
     "example": "[range] = 15–25 · [resources] = coffee, quiet zone, wifi"},
    # 06 GROWTH DASHBOARD
    {"id": "P19", "module": "06 Growth Dashboard", "title": "Weekly metrics review",
     "when": "Every Monday, with the 06 Metrics sheet up to date.",
     "prompt": "These are my metrics for the last 4 weeks: [paste the 06 Metrics table]. Analyse them like a careful consultant: 1) what improved or got worse, 2) where most opportunities are lost along the post→visit→enquiry→customer path, 3) one single priority for this week and 4) what data I’m missing to decide better. Don’t draw strong conclusions from little data.",
     "example": "Paste the last 4 rows with their headers."},
    {"id": "P20", "module": "06 Growth Dashboard", "title": "Monthly report in plain language",
     "when": "At month end, for you or your business partner.",
     "prompt": "Using this data for [month]: metrics [table], leads by status [table] and campaigns [summary], write a one-page report in plain language with: a 3-sentence summary, what worked, what didn’t, 3 decisions for next month and a table with next month’s goals. Use only the data provided.",
     "example": "[month] = January"},
]

DEMO_PROMPT_IDS = ["P02", "P03", "P09"]
