# How to get your App to $100k/mo with UGC
https://x.com/michael_dng/status/2135272073106755776
https://x.com/i/article/2134301572687699968
UGC is one of the strongest growth levers if you're in consumer tech.
Out of 100 apps that hit $100k MRR in the last 12 months, 46 of them did it with UGC.
Read our full research here: 
  <TWEET>
So it's undoubtedly something that works.
The question then becomes: How to properly run it?
Before we start, this is why you should listen to me:
- I've ran UGC campaigns doing thousands of downloads a day
- Grew our MRR figures by 465% in 41 days
- I was invited to carry out Corporate Training for $1B+ companies with COO, CMO, and 20 Head of Regions in attendance about UGC
So buckle-up, save this article, and let's get started:
## 1. Understand the math behind $100k/mo
You don't have to be good at math, but you need to understand business math
Which at the end of the day, boils down to:
> CAC vs LTV
At $20/month you need 5,000 active paying subscribers.
Say you lose 5% of your subscribers each month. At 5,000 subscribers you need 250 new customers every month just to stay where you are.
Now if you start at zero and want to reach $100k MRR in 12 months, adding 417 subscribers a month gets you there only if nobody cancels.
With 5% monthly churn, you need about 544 new paying customers a month from month one.
Let's work backwards using an example funnel. These are assumptions you can change in the calculator at the end.
- 1% of views turn into installs
- 20% of installs start a trial
- 25% of trials become paid subscriptions
> That gives us one paying customer for every 2,000 views.
To acquire 544 customers in a month we'd need roughly 1,088,000 views, 10,880 installs and 2,176 trials if UGC had to do the entire job.
Now that we understand the math, the question is:
How much can I afford to invest? (If I was bootstrapped, VC-backed startups operate on a different maths)
Say I keep $14 of each $20 payment after variable costs and I want to recover my acquisition spend within three monthly payments.
With 5% monthly churn, my expected contribution from those payments is $14 + $13.30 + $12.64, or about $40 per customer.
I'd give myself some room and start with a $30 acquisition limit.
A $1,500 test needs 50 new paying customers to hit that limit. Include creator fees, bonuses, editing, management and tools in the $1,500.
If I spend the entire budget on 30 videos, that's $50 per video. At the example conversion rate, the batch needs 100,000 views in total.
I'd write those numbers at the top of the campaign sheet before anyone starts filming.
## 2. Why UGC works and which apps it works best for
UGC works fundamentally because of 2 reasons:
- It's the fastest & most natural way to explain the value your app brings
- It's scalable on demand, both through increasing volume & through boosting it with paid ads
Which is exactly why most apps are scaling using this method
But it's not an automatic fit for all founders
It's important that you know immediately if your app is meant for this growth engine, so you don't waste time investing into it
Here are a few signs that your App that will work with UGC:
Apps where you can see the result immediately. Photo editors, room design tools and video apps.
Apps people use in a specific situation. Study tools, language tutors and travel planners. 
Apps that solve a highly relatable problem. Sleep trackers, productivity tools and screen time blockers.
I'd be more careful with products where the viewer can't make the buying decision. If an employee needs approval from their entire IT department, I'd measure qualified demos and sales, and change the math in Part 1 accordingly.
> We are aiming for an impulse purchase.
## 3. How to reverse engineer your competitors
Before the campaign starts, the most important part is research.
This is exactly how you do this:
I'd highly recommend using Grok Bot to build an automated content research system.
  <MEDIA>
The setup is fairly simple. You create 3 different bots, each responsible for a specific task.
- Bot 1: Competitor Monitoring
- Bot 2: Outlier Detection
- Bot 3: Content Analysis & Transcription
Then have all 3 bots feed into one master creative brief, which you'll give to ChatGPT to generate UGC scripts every week.
Here's how I'd set it up.
Step 1. Competitor Monitoring
Build a list of 30 accounts.
- 10 competitors targeting the same customer
- 10 creators your target customer already watches
- 10 accounts outside your niche that have transferable content formats
The last one is particularly important.
Some of the best content ideas will come from completely different industries.
For example, if I was running a UGC campaign for an AI study app, I'd also look at geography quizzes, language challenges and those street interviews where someone gets asked 5 questions for $100.
Now that you have your 30 accounts, I'd connect Grok Bot with Apify and Google Sheets.
I'd give the first bot the following instructions:
> Monitor the following 30 accounts on a daily basis.Start by collecting the last 20 videos from each account.For each video, extract the following information:Account name
Follower count
Video URL
Date published
Caption
Views
Likes
Comments
Shares (if available)
Every 24 hours, check for newly published videos and update the existing database.Record the performance of each new video at 24 hours, 72 hours and 7 days after publishing.Store everything in Google Sheets and avoid duplicate entries.
You now have a database of 600 videos that's continuously being updated without having to manually scroll through TikTok every morning.
Step 2. Outlier Detection
Now, out of those 600 videos, which ones are actually worth studying?
This is where you need to understand the concept of Outliers.
An outlier is a piece of content that significantly outperforms the creator's usual performance.
Let's take 2 examples.
- Creator A averages 200k views and recently got 1M views on a video.
- Creator B averages 2k views and recently got 100k views on a video.
Creator A did 5x their usual performance.
Creator B did 50x.
Despite Creator A getting 10x more views, I'd be significantly more interested in Creator B.
Here's the formula I'd use:
> Outlier Score = Video Views / Median Views of Previous 20 Comparable Videos
I'd start by categorizing them into the following groups.
Outlier Score Research Priority 1-3x Low 3-5x Moderate 5-10x High 10-50x Very high 50x+ Immediate analysis
These are starting thresholds you can adjust depending on your niche.
Now give Bot 2 the following instructions:
> Every day, analyze the database updated by Bot 1.Calculate the outlier score of each video using the median performance of the account's previous 20 comparable videos.Compare videos on the same platform at similar stages of their lifespan.Extract all videos that have achieved an outlier score of 5x or above.Flag potential giveaways, paid promotions, celebrity appearances and one-off events.Rank the remaining videos by outlier score and categorize them by content format.Identify recurring formats that have generated outliers across at least 3 different accounts.Save the results in a separate spreadsheet.
The last part is extremely important.
If one creator goes viral using a particular format, it could be because of their personality, existing audience or timing.
If 10 different creators with completely different audiences go viral using the same format, there's a much stronger case for testing it yourself.
That's what we're looking for.
Step 3. Content Analysis & Transcription
Now that we've identified the outliers, we need to understand WHY they went viral.
I'd have Bot 3 extract the transcripts of every shortlisted video using a transcript scraper.
> Component What to analyze Visual Hook What's happening in the first 3 seconds? Written Hook What's the text on screen? Verbal Hook What's the first sentence being spoken? Human Psychology What emotion or desire does it trigger? Content Format What's the underlying structure? Retention What makes people want to finish the video? Product Integration When and how is the product introduced? CTA How does the creator encourage action? Buying Intent What are people asking in the comments?
For visual analysis, give the bot access to the video or extracted frames. Flag anything it can't access for manual review.
Step 4. Automate your UGC scriptwriting with ChatGPT Astra 6.3
At this point, you have an AI system that's continuously:
- Monitoring your competitors
- Identifying viral outliers
- Extracting transcripts
- Analyzing content structures
- Identifying potential buying intent
- Discovering repeatable content formats
Every Monday, I'd have Bot 3 compile all of this information into one Master Creative Brief.
Then I'd give ChatGPT the following:
- Master Creative Brief
- Product information
- Ideal Customer Profile (ICP)
- Product demo and screenshots
- Brand guidelines
- Previous winning scripts (if available)
And run the following prompt:
> You are the Head of Creative Strategy for [App Name].Your responsibility is to develop high-performing organic UGC content that generates qualified app downloads and paying customers.Analyze the attached competitor research, viral outliers, transcripts, audience comments and product information.Step 1. Identify winning formatsIdentify the 3 most promising content formats based on their frequency of outperformance, repeatability across multiple creators, commercial intent and relevance to our product.Explain the underlying psychology behind each format and provide links to the original reference videos.Step 2. Generate content ideasGenerate 5 distinct content ideas for each winning format.Each idea should address a specific customer pain point, desire or use case.Step 3. Write the scriptsFor each content idea, generate 2 different hooks based on different psychological triggers while keeping the body of the video consistent.Each script should include:Target audience
Content angle
Visual hook
Written hook
Verbal hook
Scene-by-scene instructions
Full dialogue
Product integration
CTA
Reference video
Hypothesis being tested
Keep the language conversational and native to short-form content. Avoid corporate language, exaggerated claims and unnatural product placements.Adapt the underlying structure of successful videos while creating original scripts.Only use verified product features.Organize the final output into a production-ready content calendar.
Step 5. Build a feedback loop
This is where the system gets significantly more valuable over time.
Once your campaign starts running, feed your own performance data back into the system.
- Views
- Average watch time
- Retention rate
- Completion rate
- Shares
- App downloads
- Trial signups
- Paying customers
- CAC
Initially, you're relying on your competitors' data to make creative decisions.
The limitation of competitor research is that you can see a video generated 5M views, but you have absolutely no idea how much revenue it generated.
With your own data, you'll gradually figure out:
- Which hooks generate the highest retention
- Which formats generate the most downloads
- Which creators acquire the most paying customers
- Which content angles attract customers with the highest LTV
Over time, your own campaign data should become the primary source of your creative decisions.
## 4. Copy our system & formats
To save you hundreds of hours of research, my team and I have put together a database of 250 viral UGC videos that drove millions of app downloads.
Access the full database here → https://shorturl.at/MdrgI
If you go through these videos, you'll notice that UGC for consumer apps generally falls into 3 categories.
1/ Voiceover
The creator speaks directly to the camera or narrates over footage of themselves using your product.
This format gives you the most flexibility when it comes to storytelling, building trust and explaining complex features.
Common formats include:
- Product Demonstrations
- Problem-Solution
- Storytelling
- Comparisons
- Street Interviews
- Challenges
2/ Voiceless
The creator doesn't need to say a single word.
The entire video relies on visual hooks, facial expressions, on-screen text, music and product demonstrations.
This is personally my favorite format for scaling UGC campaigns because of how easy it is to replicate across different creators and localize across different markets.
Common formats include:
- POV
- Before & After
- Reactions
- Expectation vs. Reality
- Relatable Memes
- Screen Recordings
3/ Slideshows
A series of static images, screenshots and text overlays that users swipe through.
This is arguably the easiest format to start with if you're bootstrapped, considering how much of the production process you can automate with AI.
Common formats include:
- Listicles
- Educational Content
- Storytelling
- Recommendations
- Interactive Quizzes
- Step-by-step Tutorials
Finding Content Format Fit
Here's how I'd compare the 3.
  <MEDIA>
## 5. How to find and hire UGC creators
Step 1. Create a Creator Brief
Before you start recruiting creators, you need to know exactly who you're looking for.
One thing to understand is that different value propositions of your app appeal to different target audiences.
Let's say we want to run a UGC campaign for ChatGPT:
  <MEDIA>
All 5 creators are promoting the exact same product, but communicating completely different benefits to completely different audiences.
I'd recommend building a creator persona for each audience segment you're targeting.
Your creator brief should include:
- Age range
- Location and language
- Occupation and lifestyle
- Target audience
- Relevant product use cases
- Personality and communication style
- Content formats
- Reference videos
- Expected deliverables
The more specific you are, the easier the recruitment process becomes.
Step 2. Find your creators
There are multiple ways to source UGC creators.
1/ Organic recruitment (Low budget)
- Post recruitment opportunities on X, Threads, Reddit and Facebook Groups.
- Reach out directly to creators on TikTok and Instagram.
- Recruit from your existing user base.
- Ask existing creators for referrals.
2/ Freelance marketplaces
- Upwork
- Fiverr
- Contra
3/ Dedicated UGC platforms
- SideShift
- Billo
- Trybe
All of these methods can work.
It ultimately comes down to your budget, how many creators you're looking to recruit and how much time you're willing to spend managing the recruitment process.
If I was bootstrapped, I'd start with organic recruitment and direct outreach.
If I wanted to onboard 20-30 creators within a short period of time, I'd look into dedicated UGC platforms.
Step 3. Interview your creators
This is something I personally put a lot of emphasis on.
Social media is one of those games where you can immediately tell whether someone's genuinely trying to produce great content or simply doing it for a quick paycheck.
And that difference becomes extremely obvious after 30 days of working together.
Here are some questions I'd ask during the interview:
- What made you interested in working with our app?
- How would you personally use our product?
- Which creators do you regularly watch and learn from?
- What are 3 content ideas you'd immediately test for our app?
- If your first 10 videos performed poorly, what would you do differently?
- What's the best-performing video you've ever made, and why do you think it worked?
Personally, I'd prioritize the following qualities:
- Creativity
- Coachability
- Consistency
- Genuine interest in the product
- Understanding of social media
- Willingness to experiment and improve
I'd then give shortlisted creators a small paid trial to see how they execute, communicate and respond to feedback.
Remember, you could potentially be working with these people for the next 6-12 months.
The goal is to find creators who are genuinely invested in growing alongside your app.
## 6. How to structure creator compensation and incentives
There are a few ways to structure this:
- Per video. I'd use this to test someone new. Agree on whether a new opening counts as an edit or a separate video.
- Monthly retainer. I'd use this when I know how many videos I need. Spell out who writes, edits, publishes and responds to comments.
- Base fee plus bonus. I'd use this when both sides can verify the outcome. The creator gets paid for the work even if tracking breaks.
- CPM deal. You pay a set amount per 1,000 qualifying views. Run the conversion math before you agree to one.
  <MEDIA>
How to calculate your UGC ROI
Regardless of how you structure creator compensation, you should always work backwards from your unit economics.
There are 3 formulas you need to understand.
1/ Customer Acquisition Cost (CAC)
> CAC = Total Campaign Cost ÷ New Paying Customers Acquired
Include creator compensation, performance bonuses, editing, management and software costs.
2/ Maximum CPM
> Max CPM = Target CAC × View-to-Paying-Customer Conversion Rate × 1,000
This tells you exactly how much you can afford to spend per 1,000 views.
3/ Return on Investment (ROI)
> ROI = ((Gross Profit LTV × New Paying Customers Acquired) − Total Campaign Cost) ÷ Total Campaign Cost × 100%
Or, to simplify:
> ROI = (Gross Profit LTV ÷ CAC − 1) × 100%
How to apply this to your UGC deals
Now that you understand your unit economics, you can calculate exactly how much you can afford to pay your creators.
Step 1. Determine your target CAC
Start with your desired ROI and work backwards.
> Target CAC = Gross Profit LTV ÷ (1 + Target ROI)
If you're targeting a 200% ROI, divide your Gross Profit LTV by 3.
Step 2. Determine your maximum creator budget
> Maximum Creator Budget = (Target CAC × Expected New Paying Customers) − Other Campaign Costs
This is your total available budget for creator compensation, including base fees and performance bonuses.
Step 3. Structure your creator incentives
Personally, I'd recommend splitting your creator budget into 2 components:
- Base Fee: Guaranteed compensation for producing and publishing content.
- Performance Bonus: Additional compensation based on views, downloads or paying customers acquired.
The more accurately you can track conversions, the closer I'd tie your incentives to revenue.
If you're paying creators based on views, use your maximum CPM to determine your bonus structure.
If you're paying creators based on acquisitions, use your target CAC.
Always account for your guaranteed payments and operating expenses before determining how much you can allocate towards bonuses.
Ideally, you want to structure a deal where your creators have significant upside while your business maintains its target ROI.
## 7. How to manage your UGC campaign
This is exactly where I see most founders fail.
Everyone has the adrenaline to launch a new marketing campaign.
They spend hours researching competitors, recruiting creators, developing content strategies and getting everything ready for launch.
Then the first 10 videos flop.
They start losing interest, putting less effort into the campaign and eventually conclude that UGC doesn't work for their app.
One of the biggest mistakes I see small founders make is that they half-ass test everything.
They try UGC for 2 weeks, influencer marketing for another 2 weeks, paid ads for a month, then move on to whatever GTM strategy is trending on X.
6 months later, they've tried 10 different acquisition channels and barely understand why any of them failed.
Managing a campaign is just as important as launching one.
Here are the 3 principles I'd follow.
1/ Define your testing principles & thesis
Before investing a single dollar into a campaign, you should have a clear thesis around why you believe it's going to work.
Every experiment should have the following:
- Hypothesis: What do you believe will work and why?
- Variables: What exactly are you testing?
- Budget: How much are you willing to invest to validate your hypothesis?
- Sample size: How many pieces of content will you test?
- Timeframe: How long will you run the experiment?
- Success criteria: What metrics determine success?
- Failure criteria: What evidence would prove your hypothesis wrong?
Define all of these BEFORE launching the campaign.
Otherwise, you'll constantly move the goalposts based on how you're feeling about the results.
2/ Only cut an experiment when your thesis is proven wrong
There's a difference between a failed execution and a failed hypothesis.
If your UGC campaign isn't performing, there could be multiple reasons behind it.
- Wrong creator
- Wrong target audience
- Wrong content format
- Poor hooks
- Poor product integration
- Low App Store conversion
- Poor onboarding experience
- Poor product-market fit
If you've tested 1 creator, 1 content format and 10 videos, how much have you actually learned about UGC as an acquisition channel?
Very little.
You need to understand exactly where the breakdown happens before deciding what to cut.
If you've exhausted your predetermined testing budget without sufficient evidence, pause and reassess.
Give your thesis a fair chance, but be objective enough to abandon it when the data proves you wrong.
3/ Test systematically and scale systematically
Every piece of content you publish should help you make a better decision about the next one.
I'd maintain a centralized database tracking the following variables:
- Creator
- Content format
- Target audience
- Marketing angle
- Hook
- Product integration
- Views and retention
- Downloads and conversions
- CAC and ROI
Then conduct a weekly performance review with your creators.
During each review, categorize your experiments into 3 groups.
- Scale: Proven formats that consistently meet your performance targets.
- Iterate: Promising formats that need further testing and optimization.
- Cut: Experiments that have met your predefined failure criteria.
I'd also make sure every creator on the team has access to the winning videos, performance breakdowns and creative direction for the following week.
Once you've found something that works, scale it gradually across more creators, accounts, platforms and geographies.
Avoid changing too many variables at once. Otherwise, you'll struggle to identify what's driving the improvement or decline in performance.
The same discipline you apply to testing should apply to scaling.
Your goal is to build a UGC operation that gets better everyday.
## 8. How to track performance and attribution
> Your tracking infrastructure should scale with your marketing budget.
If you're spending $1,000/mo testing UGC for the first time, there's absolutely no reason to spend thousands of dollars building a sophisticated attribution system.
You can literally start with a Google Sheet.
However, once you're spending $100k/mo across hundreds of creator accounts, even a small improvement in attribution can save you thousands of dollars in misallocated marketing spend.
Here's how I'd progressively build out your tracking infrastructure as you scale.
Step 1. Track content performance ($0-$2k/mo)
When you're starting out, your primary objective is finding Content Format Fit.
I'd create a Google Sheet tracking:
- Creator
- Video URL
- Content format
- Hook
- Date published
- Views after 24 hours
- Views after 7 days
- Cost per video
- CPM
You can track everything manually or automate the process using Apify and Grok Bot.
At this stage, focus primarily on views while monitoring overall downloads and revenue.
Step 2. Implement creator-level attribution ($2k-$10k/mo)
Once you've identified winning formats and started onboarding more creators, you'll want to understand which creators are actually driving downloads.
There are 3 ways I'd approach this:
- UTM Links: Assign unique tracking links to each creator and monitor traffic through Google Analytics.
- Mobile Attribution: Use AppsFlyer or Adjust to track app installs and in-app conversions.
- Unique Discount Codes: Assign individual promo codes to creators to track conversions.
Step 3. Implement self-reported attribution ($2k-$10k/mo)
One of the biggest challenges with organic UGC is that someone could watch your TikTok on Monday, manually search for your app on Wednesday and become a paying customer on Sunday.
Your tracking link would completely miss that journey.
One of the simplest ways to capture this is by adding a question to your onboarding flow.
Where did you first hear about us?
- TikTok
- Instagram
- YouTube
- X
- Google
- App Store
- Friends & Family
- Other
This helps you capture some of the organic attribution that traditional tracking methods miss.
Step 4. Track the entire customer journey ($10k-$50k/mo)
At this stage, I'd invest in a more sophisticated analytics stack.
- AppsFlyer or Adjust: Mobile attribution
- Mixpanel or Amplitude: User behavior and conversion funnels
- RevenueCat: Subscription revenue and retention
You should be able to track the entire customer journey.
Views → Clicks → Installs → Signups → Trials → Paying Customers → Renewals
Wherever attribution allows, calculate CAC, retention and LTV for each creator, content format and acquisition channel.
You might discover that a creator generating 100k views/month is significantly more profitable than someone generating 5M views/month.
Step 5. Build a centralized attribution dashboard ($50k-$100k+/mo)
Once you're operating at this scale, I'd have my data team consolidate everything into a centralized dashboard using BigQuery and Looker Studio.
I'd categorize the metrics into 3 groups.
1/ Content Performance
- Total videos published
- Total and median views
- Average watch time
- Engagement rate
- CPM
2/ Acquisition Performance
- App installs
- Cost per install (CPI)
- Signup conversion rate
- Trial-to-paid conversion rate
- CAC
3/ Business Performance
- Total campaign spend
- New paying customers
- New MRR
- Retention
- LTV:CAC ratio
- ROI
- Payback period
I'd also start running incrementality tests to understand how many additional customers our campaigns are actually generating.
Obviously, these budget ranges are directional. Implement each layer whenever it makes sense for your business.
The more money you're investing into distribution, the more expensive it becomes to make decisions with inaccurate data.
  <DIVIDER>
If you've made it this far, I hope this article has given you everything you need to launch and scale your first UGC campaign.
I've spent the last few years building distribution systems for tech companies, and I'll continue documenting what we learn along the way.
Follow me @michaelonx_ for more on:
- Organic GTM strategies that are working right now
- The principles of distribution that will continue to work for years
- AI systems to automate your marketing operations
- Breakdowns of how successful startups acquire customers
- Behind-the-scenes experiments, results and lessons from our own campaigns
My goal is to make this account one of the most valuable resources on the internet for founders looking to master organic distribution.
Best,
Michael