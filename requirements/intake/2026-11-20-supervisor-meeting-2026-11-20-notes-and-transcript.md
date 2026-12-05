---
type: "intake-text"
id: "INT-T-085"
authorization: "AUTH-056 (proposed canonical thesis reference; meeting evidence)"
supplied_by: "human (user), as a Google Docs link in the pasted message of 2026-11-20 (INT-T-084); fetched by the lead as plain text on 2026-11-20 through the document's export address"
supplied_utc: "2026-11-20 (time of day not recorded)"
form: "transcript"
stated_nature: "Gemini quick notes, Gemini full notes and the computer-generated transcript of the supervision meeting of 2026-11-20 (start 10:23 CET) with A.F.M. Mohimenul Joaa and Subhendu Khatuya; the human states the slides labelled 'Shown to the supervisor 20 Nov 2026' were shown."
caveats: "Computer-generated transcript; the document itself says it may contain errors and can be edited after creation. Speaker attribution and wording can be wrong. The Gemini notes are a machine summary, not a record of what was said. The transcript has no text between 00:01:22 and 00:11:42 (about ten minutes, the start of the presentation). At 00:23:05 a supervisor refers to the student's 'last presentation' on routers; whether that is previous-thesis work is not known, and it is not to be used as evidence (intake rule 3). A follow-up meeting the same day was agreed (00:34:07); no record of it is in this document. The leading byte-order mark was removed; nothing else was changed."
body_sha256: "d04570bd02c664ffa7bf9bffc6d9265116aa2fb251630ed3a53c7b67020d6223"
---
<<<BEGIN-VERBATIM
Please rate the new Quick notes tab by taking a short survey.
Meeting Nov 20, 2026 at 10:23 CET


Nov 20, 2026


Token cost reduction discussion via search on demand and optimized tool policies.


Tool definition costs and optimization goals
* Omar presented an initiative to reduce tool definition sizes to lower token usage and API bills.
* Search-on-demand retrieval solutions can decrease token usage by 80% from 1 million tokens.
* Omar utilized the App World benchmark featuring 470 tools and 75 tasks for evaluations.
* The billing equation incorporates fresh input, write, read, and output reasoning cost components.


Optimization policies and inference challenges
* Omar proposed an optimization policy incorporating static tools, regime switches, stable prefixes, and memory seeds.
* Retrieval-based tool calls can reduce accuracy and increase reasoning tokens during task execution.
* Inference policies must be determined beforehand to preserve explicit caches during model execution.
* Identifying annotated benchmark datasets for multi-session user simulations remains a key project challenge.


Next steps
* [omar elansary] Research Benchmarks: Explore additional agentic benchmark datasets beyond those discussed in the meeting to validate optimization solutions. Report findings on their suitability for project goals.
* [omar elansary, Subhendu Khatuya, A.F.M. Mohimenul Joaa] Continue Discussion: Meet after the group session to conclude the discussion regarding optimization policies and inference strategy implementation.








Want to see more? View the full notes
Tip: You can always access your full notes from the left sidebar.






You should review Gemini's notes to make sure they're accurate. Get tips and learn how Gemini takes notes
Nov 20, 2026
Meeting Nov 20, 2026 at 10:23 CET
Meeting records Transcript 




Summary
Token cost reduction discussion via search on demand and optimized tool policies.

Token Cost Reduction Objectives
Discussion on reducing tool-related token consumption and formulating cost equation metrics.

Policy Mechanisms And Variables
Review of proposed policy mechanisms for tool management and equation notation adjustments.

Benchmarking And Accuracy Margins
Exploration of agentic benchmarking options and accuracy margins for dynamic caching.




Decisions
Needs Further Discussion
* Scheduling a follow-up meeting discussion The participants decided to schedule a follow-up meeting after their group meeting to continue discussing the policy optimization and benchmark data set challenges.


Aligned
* Excluding web API costs in billing equation The participants agreed to keep the web API cost component as zero in the billing equation since it is not currently contributing.




Next steps
* [omar elansary] Research Benchmarks: Explore additional agentic benchmark datasets beyond those discussed in the meeting to validate optimization solutions. Report findings on their suitability for project goals.
* [omar elansary, Subhendu Khatuya, A.F.M. Mohimenul Joaa] Continue Discussion: Meet after the group session to conclude the discussion regarding optimization policies and inference strategy implementation.




Details
Objective to Reduce Tool-Related Token Costs: omar elansary opened the meeting by stating that the core objective is to decrease tool-related token consumption in LLM applications to lower billing costs. Subhendu Khatuya reviewed omar elansary's presentation slides and questioned the visual representation of tool definition sizes relative to conversation lengths, noting that conversation text is typically much larger than tool definitions (00:01:22).
  

________________


Search on Demand and Cost Equation Metrics: omar elansary clarified that tool definitions take up significant context space and explained that testing a search on demand embedded solution reduced token usage by 80% on a baseline of 1,000k tokens. omar elansary used the AppWorld benchmark—featuring a simulation of 470 tools across 75 tasks like downloading Spotify music—to formulate a build equation incorporating fresh input, writes, reads, output reasoning, and potential external web APIs such as Tavily (00:12:44). A.F.M. Mohimenul Joaa noted that platforms like Composio and Zapier utilize MCP servers and bill based on the number of tool calls, though that specific billing structure does not apply to omar elansary's current case (00:15:46).
________________


Equation Notation and Optimization Layers: A.F.M. Mohimenul Joaa advised keeping the external web API variable in the build equation at zero contribution for now in case it appears later (00:15:46). Subhendu Khatuya and omar elansary discussed the build equation variables representing token counts and prices (such as fresh token coefficients PF and price coefficients PW), with Subhendu Khatuya criticizing the notation as misleading, prompting omar elansary to agree to rename them (00:16:45). omar elansary explained that the equation targets a single request while balancing cost reductions against maintaining output accuracy (00:18:55).
________________


Policy Mechanisms for Tool Management: omar elansary outlined the proposed policy mechanisms, which include providing a restricted task-similar list of tools to the agent, utilizing static tools like search, and limiting tool choices to three or four to prevent destroying the KV cache through frequent changes (00:20:05). Additional policy concepts discussed included regime switches, stable prefixes, and memory seeds tailored to specific user profiles, such as software engineers accessing GitHub (00:21:43). A.F.M. Mohimenul Joaa summarized that input variables and dataset analyses are needed to determine when specific policies should be applied based on tool call chains (00:23:05).
________________


Predictive Input Variables and Optimization Frameworks: Subhendu Khatuya questioned how policies and optimization layers can be predicted beforehand when a query arrives at inference time. A.F.M. Mohimenul Joaa suggested utilizing prompt optimization methods similar to DSI prompt optimization and referenced the Toolformer paper to optimize prompts and memory management using small datasets rather than retraining models (00:24:01) (00:26:05). Subhendu Khatuya and A.F.M. Mohimenul Joaa debated how inference-time decisions map to specific use cases without prior annotated datasets (00:33:20).
  

________________


Benchmarking Challenges and Accuracy Margins: omar elansary stated a lack of suitable benchmarks for multi-session and multi-user simulation testing and asked for recommendations (00:28:15). Subhendu Khatuya recommended checking agentic benchmarking websites like swbench.com (featuring SWE-bench verified, SWE-bench multimodal, and the SWE-bench family) as well as TerminalBench (00:29:45). omar elansary also raised concerns about defining acceptable interval margins for accuracy given that models produce varying answers even at a temperature of zero, while Subhendu Khatuya emphasized the difficulty of making dynamic caching and context reduction decisions on the fly during inference without trial and error (00:31:06).
________________


Meeting Conclusion and Follow-Up Plans: Subhendu Khatuya proposed scheduling a follow-up meeting in half an hour to complete the discussion and finalize the approach, to which omar elansary and A.F.M. Mohimenul Joaa readily agreed (00:34:07).
  





You should review Gemini's notes to make sure they're accurate. Get tips and learn how Gemini takes notes
How is the quality of these specific notes? Take a short survey to let us know your feedback, including how helpful the notes were for your needs.
Nov 20, 2026
Meeting Nov 20, 2026 at 10:23 CET - Transcript
00:01:22


omar elansary: Hi. Hello. Can you hear me? Nice.
Subhendu Khatuya: Can you hear me?
omar elansary: Yeah, I can hear you. How are you? Uh, can you hear me?
Subhendu Khatuya: Yes, I can hear you.
omar elansary: Yeah, great. How are you? Everything's good.
Subhendu Khatuya: Hi J, can you hear me?
A.F.M. Mohimenul Joaa: Yes, I can hear you. Sorry,
omar elansary: Yeah.
A.F.M. Mohimenul Joaa: I got a cold.
Subhendu Khatuya: Okay.
A.F.M. Mohimenul Joaa: Uh, yep. Omar, we can start.
omar elansary: Yeah. Uh can you see the the screen?
A.F.M. Mohimenul Joaa: Yes, I can see the screen.
Subhendu Khatuya: Yes.
omar elansary: Yeah. Uh so this is just a quick context so that we have a baseline to speak about. The basic idea is that we have some tools that is using the context or the tokens and we would like to decrease these tools so that the bills will be uh lower and um we pay less for the bills. Uh for that uh we have uh I have designed this




00:11:42


Subhendu Khatuya: Okay. Can can you please go to the previous slide?
omar elansary: uh uh yeah
Subhendu Khatuya: One second. Just
omar elansary: I can explain to you whatever you want if you want. I I just want I just wanted to uh make it.
Subhendu Khatuya: Yeah. So I I I am just trying to understand the size of your bar. Uh the request one request to request n. The tool definition's size is more than the conversation or is it just a
omar elansary: Yeah.
Subhendu Khatuya: representative example? Generally conversation long right?
omar elansary: No. Again. Again.
Subhendu Khatuya: Generally conversation is long just they do the tool call in between. So in general the size of the conversation should be large than tool definitions or what do you
omar elansary: True.
Subhendu Khatuya: present here because I can see the part size of tool definition is much larger than the conversation
omar elansary: And here in here
Subhendu Khatuya: here.
omar elansary: um if we for example let's say in the beginning first request the first request the conversation or the task is less than two.




00:12:44


omar elansary: This is just a this is just an abstract level of understanding the idea. But as you say the in in in the in request conversation is higher than the than the tools. I want to only see to to say in here that um uh uh how much is the tool definition taking out of the context. Not this is just this is this might be a problem of uh uh showing the ratios but want I wanted to just tell you that the two definition how much does it take or how uh could it take from the requests that you are actually sending. uh so that um our policy is trying to decrease this as much as possible this part this two definition parts or let's say this part let's say the resources part okay uh yeah and this I have tried the
Subhendu Khatuya: Okay.
omar elansary: search on demand which is an based u solution and we found ourselves if we gave all tools we will have nearly 1 million uh one 1k K uh sorry yeah what 1,000k uh tokens and if we would like to do the search social demand we will decrease it by 80%.




00:14:03


omar elansary: Um and this was on two different algorith uh two different models. Um and uh the uh benchmark that I'm using is called app world if you know it. It's basically uh a simulation of someone who has task and they have some apps that's connected and those apps are nearly 470 tools and the tasks are 50 75 to tasks and each task is um uh there are different scenarios like for example download the Spotify music from the likes there are different scenario of download my the Spotify music from the the libraries and stuff like this. Um, in here um We then uh thought of this u policy or this uh build equation for one request which we have different aspects contributing in the bill. So we have the um fresh input and then the write and then the read where and then the output where it has the reasoning and then this one is in the literature but I didn't yet use it. uh which is basically the if for example a web or something holds up uh and pay we pay for the API like Tory or um something on web uh we we need to use we still did not yet use this at all um but this is one of the questions that we'll be asking you afterwards




00:15:46


A.F.M. Mohimenul Joaa: Uh yes. So I I think I can uh add a little bit on the T part. So uh Subhendu there are multiple frameworks like composio zo uh this not zapier composio and zapier so they have uh thousand of tools okay they have their mcp server one mcp server with all the tools built in so if you want to use them they bill you uh on how many tools you are calling so that is also one billing but I think for your case it's
omar elansary: Yes.
A.F.M. Mohimenul Joaa: not there Okay.
omar elansary: Yes. Um that's why we didn't test it. So should I remove it from that? I mean the build equation will be the same but until now it's considered as zero. I wanted just to to keep it as this. So I would never uh confuse it or I would never um remove it because it might happen to to to appear. I don't know. Should I just remove it?
A.F.M. Mohimenul Joaa: Uh, no, you can keep it.




00:16:45


A.F.M. Mohimenul Joaa: I think it's just not contributing anything.
omar elansary: Yes. Yes.
Subhendu Khatuya: So what do you mean by PF? P is the number of tokens, right?
omar elansary: Yes.
Subhendu Khatuya: and f.f. What do you mean by that?
omar elansary: F.F means that the um fresh tokens for this uh request and then in the um PF is the number of tokens uh coefficient multiply by the input and PW is the number of token coefficient for the weight multiply by the W
A.F.M. Mohimenul Joaa: uh so the co coefficient is actually the price.
omar elansary: is Yes.
A.F.M. Mohimenul Joaa: Okay. Am I correct?
omar elansary: Yes.
A.F.M. Mohimenul Joaa: Okay. So,
Subhendu Khatuya: Okay.
A.F.M. Mohimenul Joaa: PF, PW, PR, P 0 those are the price price of input token uh cash
omar elansary: Yes.
Subhendu Khatuya: And if WR those are absolute number,
A.F.M. Mohimenul Joaa: data
Subhendu Khatuya: right? How many you got input tokens? Those are the count of tokens, right?
omar elansary: Yes. So um that's that's when we try in our policy to to decrease.




00:17:54


Subhendu Khatuya: Yeah,
omar elansary: So for Okay.
Subhendu Khatuya: I think it is very uh uh what I would say we we can represent it very simply right this thing there it is a very simple
omar elansary: Um,
Subhendu Khatuya: equation right but uh I think pfpw the notation is very misleading yeah anyway fine
omar elansary: yeah. Okay. No worries. I can change the the the namings. Um, because I mean P is the price and F is the token. So that's that's why P here. But I can remove this. But what I wanted to to present in here that um we have different aspects to play on like we can decrease the pressure input, we can increase we can decrease the cash read and whatever. The thing is that we are playing around with these uh price decrease and increase. So this is actually I want to say that this is only for one request. So um in the end I will be asking uh to guide me upon different requests and different sessions. let's say multiple turns and multiple sessions.




00:18:55


omar elansary: Uh but just here to to get a quick uh overview of like for example if we decrease the tools this would decrease the fresh input and would also decrease the fresh the the the right uh because you would be writing everything in the cache at once. Um and also decrease the right the read. But uh uh um uh the problem is that uh what about the accuracy? Because we have another uh uh aspect of accuracy not only the bill because we would like to decrease the bill but keep the accuracy nearly the same or as um let's say yeah as much as possible the same. Um so we have the algorithm of searching.
Subhendu Khatuya: Now what is your policy? How you are achieving this?
omar elansary: Huh. Okay.
Subhendu Khatuya: How you are offering fewer tools? What is your policy? You said you wrote where each part of the policy acts right on top of the table.
omar elansary: Here is the person.
Subhendu Khatuya: What is the policy?
omar elansary: Here is the person.




00:20:05


Subhendu Khatuya: Okay, then can you explain this first before going there?
omar elansary: Sorry. Uh so basically the policy is uh if we have if we can allow a list of tools to be represented to the to the agent so that the agent can use these tools. So one of the ways is to allow the list of tools which is uh basically the agent might be using or the agent could be like if we have the task we can um uh see what is the task is and uh find out what are the tools that are uh quite u similar and then put these tools to the agent so the agent could use it. But the problem is that if we keep using the two, if using the tool if we keep uh uh changing the tools this will destroy the KV cache and then we will have to pay for the KV cache a lot uh so the idea was um let's say we have uh uh static tools like for example search uh uh do something like uh call for something these tools are general it has what is the tool is okay so and then the agent when we uh would like to think of something or like for example let's say this tool is not the same or this tool is not working it has to search more it has to think more so that it is only three to four tools given and this agent




00:21:43


omar elansary: goes through different uh paths or trajectories. So um this is the we call the regime switch depending on how many tools it uh or the few tools we have will it change the tools depending on the task and then the stable prefix is the idea of having same tools all the time like for example search um execute and whatever the memory seed is that we we actually be giving as as the first uh let's say for example across sessions for the same user this user is a software engineer so we'll be using mainly GitHub or whatever uh so we will be giving these tools or the memory of of of these um and also um in here we will be having different uh users so like for example probability of him coming out and asking of something but this is not yet tested Um and the search and demand is the one of the tools in the prefix. And finally what we actually learned from this. So this is the um policy.
A.F.M. Mohimenul Joaa: Uh so let me summarize this whole thing.




00:23:05


A.F.M. Mohimenul Joaa: I think there is it's a little bit complex. Okay.
omar elansary: Okay.
A.F.M. Mohimenul Joaa: So Shu what we want to do is like we uh we we have to find some
omar elansary: Mhm.
A.F.M. Mohimenul Joaa: kind of input variables. For example, uh in your last presentation, you have shown like performance versus cost trade-off variable. So when you change the variable, uh what happened is like the model ranking changed. I'm talking about the routers. Okay.
omar elansary: This
A.F.M. Mohimenul Joaa: So uh so Subhendu so can we get this kind of uh input variables where the data set it at hand can be analyzed and we may find some input variables like okay there are a long chain of tool call in this data set so we will have this policy there are no chain of tool call in this data set so we will not use this policy the number of tool calls said. So, are very high. So we will dispose this policy. So something like that.




00:24:01


A.F.M. Mohimenul Joaa: Okay. Because one answer will not yes.
Subhendu Khatuya: But that you have to predict beforehand, right? How you will predict beforehand.
A.F.M. Mohimenul Joaa: Yes.
omar elansary: Mhm.
A.F.M. Mohimenul Joaa: Uh obviously we need some kind like for example there is a thing called um what is the name of that?
Subhendu Khatuya: So there is a paper called tool former. Okay.
omar elansary: Yes,
Subhendu Khatuya: So
A.F.M. Mohimenul Joaa: Yes.
omar elansary: I know.
A.F.M. Mohimenul Joaa: and uh wait I forgot the name DS by what is it called?
omar elansary: Give us Give us a hand. Let us help you.
A.F.M. Mohimenul Joaa: Okay. So there is a thing called uh DSI prompt optimization. Okay. Uh Subhendu maybe you already know.
Subhendu Khatuya: I know. Yeah,
A.F.M. Mohimenul Joaa: Yes. Yes.
Subhendu Khatuya: I know it.
A.F.M. Mohimenul Joaa: So this is the idea would is like you have a small data set uh and you optimize the prompt based on the data set. Okay.




00:25:00


A.F.M. Mohimenul Joaa: So the input output pair you will obviously give and you will not train the model rather you will just figure out like the prompt which the prompt which works best for that. So similarly here let's say I have a list of tools uh I don't know the policy and my setting is totally different because everyone's settings is different. Okay. And for that case I have to figure out like what should be the policy. Should I always keep the explicit cache? Should I use all the tokens like all the context window that is available like 1 million or should I reduce it to maybe 100k? Um should I use all the tools at with the prompt? Can I use procedural memory? So for example procedural memory is like the skill.md files. Okay. So you don't give the tool calls rather you keep a file where you say okay you for this specific task you follow this uh steps 1 2 3 4 okay and there are so many other approaches also so it's a very how should I put it




00:26:05


Subhendu Khatuya: Now what I want to understand I understand that you have many layers for the optimization right
omar elansary: Yes.
Subhendu Khatuya: you can optimize in case of uh cast prefix or you can optimize in memory writing or something else.
A.F.M. Mohimenul Joaa: Mhm.
Subhendu Khatuya: So some of the layer I think can be fixed that can be applicable for any of the use cases right. But for the policy
A.F.M. Mohimenul Joaa: Not not true. I mean some of the layers are can be fixed in term of like which is good which is bad but you cannot get the number for each case like each number will not work for all the cases. Okay. Uh maybe I can give you example. For example,
Subhendu Khatuya: then in the first slide whatever Omar had shown that fewer tool calls in the first slide uh how we have taken those decision in each layer of The optimization. Have you taken in huristically or do you have any framework to make those decisions?
omar elansary: Please me.
Subhendu Khatuya: Because I thought that yeah this idea.




00:27:07


omar elansary: Um,
Subhendu Khatuya: What do you mean by search on demand? What is the framework behind this?
omar elansary: session demand is basically a retrieval algorithm. So if
A.F.M. Mohimenul Joaa: So instead of giving all the tool calls uh with the prompt as a schema uh he is just giving a retrieval tool call. So what happens is like the LLM figures out okay I need a tool call for sending a mail. He retrieves uh he he used this query to retrieve the real tool call.
Subhendu Khatuya: Okay. Uh so that can be applicable for any other use case also, right?
A.F.M. Mohimenul Joaa: No, no, no. I mean you useful but then again you have to understand like um when you are using a retriever tool call it will use more uh more tokens more reasoning tokens
omar elansary: And it's not accurate.
A.F.M. Mohimenul Joaa: and not always accurate.
omar elansary: Not always accurate because the task is because the task because the task is
A.F.M. Mohimenul Joaa: Yes, performance also drops.
omar elansary: is most of the time not we can find the keywords or the the normal retrievalss are not working correctly.




00:28:15


Subhendu Khatuya: Yes. So, uh for each of the task or for each of the query you need some sort of policy beforehand, right? And accordingly you will decide which layer you will optimize. Is that right?
A.F.M. Mohimenul Joaa: Yep. Yep. Yep.
omar elansary: Yes.
Subhendu Khatuya: Okay. Then uh uh what is the main missing part here? Do you need to prepare some sort of data set to train something or what is the missing part to solve this puzzle?
omar elansary: Um till now um my main problems or the main question is that um I have tested for one request but the main thing is that the benchmark for using different users with different uh uh let's say for the same user but different sessions I can't find a benchmark to describe like this. So what I thought of maybe um after your recommendations Jo and um how do you spell your name again?
A.F.M. Mohimenul Joaa: Subhendu.
Subhendu Khatuya: Yeah.
omar elansary: Yeah. Yeah. Nice. So um um um after your recommendations um I was thinking of basically simulating users let's say for example 10 users each user has its memory has its stuff and then each and then selecting for each users the the the app called uh uh tools but this would be actually synthesizing the benchmark itself.




00:29:45


omar elansary: So if you know any benchmark or if you know anything I could test our ideologies or our our solutions on it would be really good.
Subhendu Khatuya: Yeah, I think for your case any of day. They Agentic benchmarking will work right there are many agentic data set or agentic benchmark where there are many tool calls right uh if you go to uh swbench.com website just search
omar elansary: Yes.
Subhendu Khatuya: there uh
omar elansary: Mhm.
Subhendu Khatuya: just type in the yeah swbench.com yeahben just uh yeah press enter Yeah,
omar elansary: Uh, which mode
Subhendu Khatuya: I go to the first side here. So there are many variation of this framework but there are many benchmarks. You can see SWEBench verified SWEBench multimodel and in bottom of the page you can see SWE under SWEBench family there are many of the benchmarks. This is I think only coding or some sort of benchmark. But there are other benchmark like terminal bench. There are many data sets.
omar elansary: Okay.
Subhendu Khatuya: So I think I am also working with some other students for routing uh for agentic data sets routing only.




00:31:06


omar elansary: Mhm.
Subhendu Khatuya: But I think you are working inside a single model. You are your optimization target is slightly different. But you can get the data set or benchmarking from agentic data sets. Then you can fix one model or two model. Then you can do the experiment.
omar elansary: Okay.
Subhendu Khatuya: You may not have to do for multiple models because my task is to route between multiple models. But here you are trying to inside a model how you can optimize further. That is your goal.
omar elansary: Yes. So maybe I will check again for benchmarks and I'll let you know what what do they found. Uh and the second thing is that um we are actually optimizing for also the accuracy but coding the accuracy is what is an interval margin? What is the margin that is acceptable for the accuracy? Because models always give not the same answers even though the temperature is zero.
Subhendu Khatuya: no the one thing I want to understand you have to take the decision on the fly right at the time of inference only when a query comes you have to take the decision you can't do trial and error thing and you can show that okay we are improving see just seeing a query you can't say that I will reduce the context size or I will c this part of thing that you can't do right you have to take the decision on the fly whatever you




00:32:27


omar elansary: Um,
Subhendu Khatuya: want to do that part I am not getting how you will do that
omar elansary: yeah. for the first
A.F.M. Mohimenul Joaa: Yes, that's why I said like it it should be a a uh task before the uh query comes. So for for example, prompt optimization, you have the data set beforehand and you write the prompt before even uh the first
Subhendu Khatuya: Yes.
A.F.M. Mohimenul Joaa: query is asked.
Subhendu Khatuya: Right.
A.F.M. Mohimenul Joaa: So in this case we what we are doing we are also doing the same thing. We are also optimizing the prompt but in a different way. Instead of writing the prompt we are writing uh figuring out how to manage memory, how to figure out how which approach to give the tool schema to the LM, uh how much to give to the LLM, uh how much uh which other different ways to give to the LLM so that it can
Subhendu Khatuya: Yeah. So, so for all of these scenarios,
A.F.M. Mohimenul Joaa: retrieve information.
Subhendu Khatuya: your policy will change, right?




00:33:20


A.F.M. Mohimenul Joaa: Yes.
Subhendu Khatuya: And it will vary depending on your taskware query at at your hand.
A.F.M. Mohimenul Joaa: Yes.
Subhendu Khatuya: So, but how you will do that?
A.F.M. Mohimenul Joaa: Yes.
Subhendu Khatuya: That is my question. See, for multiple model routing,
omar elansary: We
Subhendu Khatuya: what I am using as the training data, I know that
A.F.M. Mohimenul Joaa: Uh no no sh I think I think I didn't uh I I haven't been able to put the information correctly. So when a query lands and when you are supposed to give the answer of the query you cannot change
Subhendu Khatuya: Right.
A.F.M. Mohimenul Joaa: anything because you have already initialized the LLM with the tools and the prompt and now if you
Subhendu Khatuya: Yes. Right.
A.F.M. Mohimenul Joaa: change anything then the whole explicit cache will be lost.
omar elansary: Yes.
Subhendu Khatuya: Right.
A.F.M. Mohimenul Joaa: So what we have to do is like I have to create a data set of the input and output beforehand because the settings the specific use case that you have is actually different. You either have a customer support or maybe uh whatever they




00:34:07


Subhendu Khatuya: Yeah, that's why I'm saying at the time of inference, you have to match somehow your previous thing, right? You already know that this is kind of mapping to this sort of use case and for this particular sort of use case, maybe optimizing the memory layer should be sufficient. those sort of information you have to predict right but
A.F.M. Mohimenul Joaa: Yes. Predict from the data set.
Subhendu Khatuya: uh yeah but we don't have any that such annotated data set right
omar elansary: No,
A.F.M. Mohimenul Joaa: Um, no. Maybe we we we if we if we search we can find some because uh
omar elansary: I can I can search more but the question is just to make sure that I'm understanding uh both of you correctly because when I think about this it could be happened by a gated um user or pig permissions.
Subhendu Khatuya: yeah I think we by another meeting Jo and Omar. So can we just meet uh after half an hour maybe again just to complete this
omar elansary: Yeah, for sure.
Subhendu Khatuya: discussion if you are available so we think we can meet after our group
omar elansary: For sure. Yeah, for sure. Um yeah,
Subhendu Khatuya: meeting is that fine for you?
A.F.M. Mohimenul Joaa: Okay. Okay. Okay.
omar elansary: for sure.
A.F.M. Mohimenul Joaa: Perfect.
omar elansary: For sure.
Subhendu Khatuya: Yeah Omar we'll just ping you I think we can complete the discussion today uh and take
omar elansary: Okay.
Subhendu Khatuya: some Yeah.
omar elansary: No worries. Okay. Thank you. Nice for meeting you and waiting for the next
A.F.M. Mohimenul Joaa: Okay. Bye-bye.




Transcription ended after 00:35:50


This editable transcript was computer generated and might contain errors. People can also change the text after it was created.
END-VERBATIM>>>
