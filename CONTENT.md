# Basitech social content guide

This guide is for whoever writes Basitech's weekly posts, including Claude's scheduled task.

## The company

- **Basitech Solutions Limited**: "Building Advanced System In Technology" (use this exact wording).
- A software development company in Abuja and Lagos, Nigeria, that also works with clients in Ghana.
- Founder: Abdulbasit Alaka-Yusuf, a software engineer with a BSc in Computer Science from the Catholic University of Ghana, who has built web applications since 2020.
- Website: basitech.com.ng · Email: info@basitech.com.ng · WhatsApp: +234 705 192 7036
- Headline: "Software that fits the way your organization works."
- Services:
  1. Websites and web apps
  2. Custom software and apps, for any sector
  3. Payments and integrations (Paystack, Flutterwave, email, SMS, APIs)

## Real work: the only projects and claims you may use

| Project | Facts you can state | Screenshot in `source/` |
|---|---|---|
| NIoB FCT Chapter member portal | Admin and member portals for the Nigerian Institute of Building, FCT Chapter. Member registration and approval, dues, payments and discounts, events, projects, announcements, expense, cheque and imprest tracking, and automatic email notifications. A member uploads a payment receipt, the admin is emailed and approves it, and the member is notified. Built with Laravel and MySQL. | niob-portal.jpg (names blurred) |
| School management system | A Basitech product, currently being rebuilt. Manages sessions, staff, students and parents. | school-system.jpg |
| Logic Professional Services (lps.com.ng) | A website for an audit, tax, actuarial and advisory firm. It replaced a slow WordPress build with hand-built pages. Basitech also recovered their business email after a blacklisting and moved their hosting. | lps.jpg |
| Claricent Company Limited (claricentgroup.com) | A corporate website for a construction and engineering services company in Ghana. | claricent.jpg |
| Bright Bloom Girls Foundation | A website for an NGO focused on girl-child empowerment. | bright-bloom.jpg |
| Pharmacy inventory system | Stock, sales, low-stock alerts and reports. Started as a final-year project and still being extended. | pharmacy-inventory.jpg |
| New product | A second Basitech product is "coming soon". Its name and details are secret: never guess or describe it. | — |

**Never invent** clients, numbers, results, testimonials, awards, prices, team size or features. If a post needs a fact that isn't here, leave it out.

## Voice

- Clear, confident and helpful. Write like a senior engineer explaining something to a business owner.
- Plain English, short sentences, no hype words ("revolutionary", "cutting-edge", "seamless").
- Speak to Nigerian business owners, school owners and administrators, professional bodies, clinics and NGOs.
- End most posts with one call to action: a question, "Send us a message", or basitech.com.ng.
- LinkedIn: 80–200 words, line breaks between ideas, 3–5 hashtags at the end.
- X: under 250 characters (links count as 23), one idea per post, at most 1 hashtag.
- **X posts must NOT include the basitech.com.ng link**: X currently blocks the domain as a false positive. End X posts with "DM us to start a project" (or "DM us") instead. LinkedIn posts can keep the link. Remove this rule once the founder confirms X has cleared the domain.

## Weekly mix (5 days a week)

- LinkedIn Page: one post a day, Monday to Friday, at 9:30am Lagos time, always with an image.
- X: two posts a day at 10:00am (the LinkedIn topic, shortened, with the same image) and 3:00pm (text only: a tip, question, project detail or quick take).
- Wednesday's LinkedIn post and 10:00 X post use the week's flyer, saved as drafts (see "Flyers" below).
- Rotate between project spotlights, practical tips for business owners, product updates (school system, coming-soon teaser), a "behind the build" engineering post, and a timely explainer when relevant news exists.
- Don't repeat a topic or headline from the past three weeks. Check the previous weeks' folders in `social/`.

## News, trends and controversies

- Only cover topics in tech, business, payments, data protection (NDPA/NDPC), fintech outages, scams, edtech and digital government services.
- The purpose is to **clear up confusion**: what happened, who it affects, and what businesses should do. Cite the official source.
- Never attack named companies or people. Never take sides in party politics. Skip tragedies.
- Don't post anything that hasn't been confirmed by a reliable source.
- **Posts are scheduled in Buffer at their set times (the founder asked for this on 6 December 2026). They go out without review, so check every claim against this file first. If a channel would go over the free plan's 10 scheduled posts, save the extra posts as drafts.**

## Images

- Render images with `tools/render.py` (layouts: statement, list, spotlight, showcase, teaser). Keep titles short.
- Save each week's images in `social/YYYY-MM-DD/` (the date of that week's Monday) and push them to `main`. Buffer uses the public link `https://raw.githubusercontent.com/olumide1807/basitech-media/main/social/<folder>/<file>.png`.
- Never upload unblurred screenshots that show real people's names, emails, phone numbers or money owed.

## Holiday posts

The founder chose this on 19 December 2026 (see `social/2026-12-21/fri-christmas-tree.json` and `.png`).

- On a public holiday or festive day (Christmas, New Year, Eid, Independence Day and so on), that day's LinkedIn post and 10:00 X post are a greeting with a big, dramatic illustrated image. Don't use a plain text card.
- Build it with `tools/flyer.py` (`object` layout) and an SVG `art` drawing of a symbol of the day (for example a glowing Christmas tree with a star, lights and gifts). Make it rich: a glow, light, colour and depth. Keep the navy background, logo and footer.
- The headline is the greeting (e.g. "Merry\nChristmas."). The line under it is "From Basitech Solutions Limited to you."
- **Never mention the founder by name in holiday posts**, in the image or the text. Sign off as Basitech Solutions Limited.
- The text can be warm and short, with punchy lines (e.g. "For one day, the dashboards can wait."). The usual rules on facts still apply.

## Flyers (Wednesday, saved as drafts for review)

The founder chose this on 15 December 2026, adapted from Koladele Olaitan's free "Flyer Carousel" prompt (publikphigor.com/gift). `social/flyer-sample/` is the reference: match its look.

- **When:** every Wednesday. Wednesday's LinkedIn post and Wednesday's 10:00 X post use one flyer image, and both are **saved as Buffer drafts**, never scheduled, so the founder can check and schedule them himself. The other days keep their usual images and are scheduled as normal.
- **Build:** write a flyer spec in the week's folder and run `python3 tools/flyer.py social/YYYY-MM-DD/<name>.json social/YYYY-MM-DD`. It saves `<name>.png` (1080×1350). The fields are documented at the top of `tools/flyer.py`.
- **The house look:** brand navy and blue, Plus Jakarta Sans, a small logo and basitech.com.ng at the foot. Two layouts: `object` (one big object on the navy grid: the till receipt, or an illustration drawn in SVG) and `screen` (a real screenshot from `source/`, cut off by the frame, with the key part circled). Alternate them from week to week.
- **The picture stops the scroll.** One striking object or screen that belongs to the topic and takes most of the flyer. A plain title card is a failure. The idea must be clear in two seconds.
- **Few words.** A headline under ~40 characters and at most one line under it. If the script warns that it shrank text, cut words rather than accept the smaller type.
- **Screens:** crop to a part that shows no names, emails, phone numbers, bank details or amounts, and circle the one thing the flyer is about.
- **Facts:** the same rules as every post. Only what's in "Real work" above, no invented numbers or results, and keep the calm voice (no jokes that make claims).
- **Check before saving:** look at the PNG at full size. Text readable, nothing cut off or overlapping by accident, nothing private on a screen.
