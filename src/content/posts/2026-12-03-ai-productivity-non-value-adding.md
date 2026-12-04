---
title: Unlock AI Productivity Through Deleting Non-Value Adding Steps
date: '2026-12-03'
tags:
  - Ideas
image: /assets/images/ai-productivity-non-value-adding/claude_battery_pack_render.png
---

Another entry in the diary of an aspirational polymath.
# **The Claude Battery Pack**

![Image](/assets/images/ai-productivity-non-value-adding/claude_battery_pack_render.png)
*Soon, saying "Claude designed battery pack" will be as silly as saying "CAD designed battery pack."*

Over the past two weeks I have [designed a 2.7 kWh 600 A battery pack with Claude](https://x.com/CKalitin/status/2125026524575498490?a=bnQnXqGOk0W2Ku1p00s&s=20), and when the components arrive I will assemble it in a single evening.

This project came up because of my experience on the UBC Solar student design team, which [I've](https://ckalitin.github.io/posts/ubc-solar-mistakes/) [written](https://ckalitin.github.io/posts/solar-integration-draft/) [about](https://ckalitin.github.io/posts/fsgp-team-insights/) [before](https://ckalitin.github.io/posts/ubc-fsgp-2025/). UBC Solar is currently building its 4th generation car, and has spent 2 years on design, manufacturing, and assembly of the battery pack. I often ideate out loud during this work about how long it will be until you'll be able to prompt Claude: "design a control board for our battery pack, consult competition reg's, make no mistakes" and get something workable out of it. Two weeks ago this experiment began, and the answer is it was possible [5 months ago](https://platform.claude.com/docs/en/models/fable-5/overview).

In the limit of LLM ability, design work will become instant and free. This project is an excellent illustration, having had design completed 50x faster than a student team and for only ~\$50 in tokens (Claude Max subscription).

When design work is instant, everything else becomes the limiting factor - which mainly includes manufacturing and shipping time. [This reflects Amdahl's law and what is occurring with solar arrays](https://ckalitin.github.io/posts/terraform-solar-costs/#:~:text=work%2E-,As,costs,-%2E), where the magic silicon that produces current is only ~30% of the cost. Even if solar modules were free, 70% of the cost of solar arrays would remain. Hence, that will be the true limiting factor.

I recently read [The Origins of Efficiency by Brian Potter](https://stripe.press/book/origins-of-efficiency), and gained an excellent mental model for how to approach such problems. The distinction between value-adding steps and non-value-adding steps in production is critical to this discussion and deleting non-value-adding steps will be how we unlock the majority of the benefits of AI productivity in the physical world.
# **Value Adding Steps & Manufacturing**

As described in The Origins of Efficiency, value-adding production steps are those that perform a transformation that increases the value of a product. The book describes these steps as either shaping ([eg. CNCing metal](https://www.youtube.com/watch?v=65rfapjyp1w)), chemical ([depositing ruthenium onto a silicon wafer](https://youtu.be/frYSOKvNiiE?t=1778&si=pbsbzGtFQKtNFcJQ)), or assembly ([assembling individual battery cells into a battery pack](https://x.com/CKalitin/status/2125140061083910238/photo/1)).

This is in contrast to non-value-adding steps. These are usually scaffolding around value-adding steps that don't add value to the final product themselves. For example, moving aluminum stock from a loading dock to a CNC. This step is required for the CNC to perform a value-adding step on the aluminum, but a plate of aluminum has the same intrinsic value no matter its position.

At this point it's important to note that the framework of value-adding steps is meant for analysis of production, not of markets. Your laptop is much more valuable *to you* in your hands than at the end of a production line. However, the laptop *itself* is equally valuable in both states. An additional example is that when you buy a can of Coke you don't care if it took 319 days of shipping for it to arrive on the shelf - that step doesn't increase the value of the can at all. *(The Origins of Efficiency Footnote 456: Böhm-Bawerk (Capital and Interest, 1890, p. 90))*

![Image](/assets/images/ai-productivity-non-value-adding/lead_time_breakdown.png)
*[Claude Artifact website link](https://claude.ai/artifact/YWBn964BnDVJKUuALKMcXd) - [Claude artifact zip archive](/assets/value-adding-time-claude-battery-pack.zip).*

I had Claude do an analysis of the percentage of time each of the elements of the battery pack goes through value-adding steps. The results above show us that nearly every part is below a 1% [value-adding time fraction](https://x.com/CKalitin/status/2128645725546573935?a=VcyWP2AvGf7T3mluHmo&s=20). Note that these are for the Claude-designed parts that we need to get specially manufactured, not off-the-shelf parts like the inverter or battery cells.

# **Unlocking AI Productivity Comes From Reconfiguring How Work Is Done**


![Image](https://raw.githubusercontent.com/CKalitin/claude-battery-pack/master/lanes/pcb/renders/hero/bms_hero.jpg)
![Image](https://raw.githubusercontent.com/CKalitin/claude-battery-pack/master/lanes/pcb/renders/hero/led_hero.jpg)
![Image](https://raw.githubusercontent.com/CKalitin/claude-battery-pack/master/lanes/pcb/renders/hero/flex_hero.jpg)
*The three PCBs that make up the Claude Battery Pack.*

The most egregious example of low value-adding time fraction is the PCBs in the battery pack, where the majority of the time is spent waiting for components to arrive for assembly to begin. I got quotes for the PCBs from PCBWay, NextPCB, and JLCPCB. All three of them require >3 weeks to manufacture and assemble the PCBs, with some taking up to 5 weeks.

The benefits of using AI to design PCBs for prototyping will only be realized when PCB lead times are measured in days, not weeks. Note that this is mostly a logistics problem, having ready stock of the components any customer might be using on their PCB such that once the PCB itself is manufactured you can put it into a pick and place machine immediately. I believe (excluding shipping) value-adding time fraction of PCBs could be >=50%, not <1%.

This is particularly an issue for PCB prototyping. The largest PCB line in America is for Starlink user terminals in Bastrop, Texas and they certainly have a value-adding time fraction greater than 1%. The framework of value-adding steps is mostly used in high-scale manufacturing, so prototyping usually doesn't get to feel the benefits.

**Aside on Human-AI Interfaces**

This section thus far was meant to illustrate that unlocking the majority of the value of using AIs for designing and manufacturing physical systems will come from reconfiguring how work is done. 

This phenomenon has already been experienced in programming, where reviewing code manually is an extremely antiquated activity. I used to review the firmware written on UBC Solar, now it's extremely obvious that AI reviews are orders of magnitude faster and catch more errors.

Next, we will see the age of mechanical engineers begrudgingly being forced into the age of letting the agents do their CAD for them. Using SolidWorks (or if you're a good person, Onshape) to manually create parts and drawings will be as antiquated as drafting machining drawings by hand.

It's important to note that integrating AI into your human workflow will not be as big of an unlock as handing off all of the work to AI. The corollary of programming is again present here, where the first AI tools were IDE extensions that allowed you to write code with AI and now we just prompt Claude to change the codebase. 

Mechanical engineers won't be using CAD software with AI features. They will be using AI to create parts and assemblies for them.
# **How Do YOU Solve This?**

The thing that gives me hope that we will solve the problem of low value-adding time fraction production processes is that there will be a tremendous economic incentive towards it.

The reason McMaster-Carr's business model is successful is because engineer time is expensive. It is easily an order of magnitude more expensive to order many products from McMaster-Carr instead of, for example, AliExpress. However, because engineer time is worth ~\$1k USD / day, the shipping time dominates the cost analysis. If shipping delays your project one day, you've just cost \$1k in engineer time.

Similarly, the highest cost in prototype development will soon be waiting for prototypes to arrive. If design is 10% of the time spent on a prototype, 10% is manufacturing, and 80% is shipping, solving shipping could get you 5 iterations in the same time you previously got one.

In the case of the Claude Battery Pack, the timeline could be accelerated 1-2 weeks if the manufacturers had all parts on-hand to assemble the PCBs or if they optimized for lowering time spent waiting for parts. Or, a US-based ([or Canada-based!](https://x.com/realwillreil/status/2127583556838867083?a=seviW7GZiQMJ68mfrO4&s=20)) PCB fab could implement those PCB assembly time solutions and cut down on trans-Pacific shipping times!

Extremely fast design time makes geographic colocation more valuable, because non-value-adding shipping time can be reduced. Depending on the technology, this either incentivizes decentralization of production, or if the customers can be moved, the centralization of customers.

This example is meant to illustrate that unlocking AI productivity in manipulating physical matter will come from a million little places.

Sourcing the prismatic cells for my battery pack was an annoying process of having Claude track down every battery cell distributor's website, emailing them, and going back and forth for a few days. There's another business someone could start!

Efficiency unlocks are present throughout the entire economy, and it will take a million individual decisions to implement all of them. The best results will come from people who couple an efficiency unlock with a particularly suitable business model.

For example, this battery pack likely would not have been possible without [Send Cut Send](https://x.com/CKalitin/status/2125026524575498490?a=ehk3FfmlpwUbTk_h828&s=20). If I had to have Claude coordinate manufacturing the metal components of this battery pack with individual machine shops or China, it would have taken far longer and I would not have had accurate cost estimates. Thus Send Cut Send unlocked AI productivity without that being their primary goal! Send Cut Send coupled unlocking efficiency in the economy with a business model that allows them to sustainably self-fund growth ([until an accelerated pace was required](https://sendcutsend.com/blog/sendcutsend-is-building-americas-anything-factory-with-1b-commitment-to-u-s-manufacturing/)) and save engineers time (which, again, is expensive!).

![Image](/assets/images/ai-productivity-non-value-adding/value_adding_vs_lead_time.png)
*Another beautiful Claude chart. Note that PCBs have a higher value-adding time fraction than Send Cut Send parts because of the chemical steps of PCB manufacturing taking ~10 hours. If you want to solve this, increase all these percentages to as close to 100% as you can manage.*

If you want to solve the problems that will unlock AI productivity in the future, pick any production sector that has high lead time and low value-added time fraction and move it to the left or bottom-left of the chart above. Either decrease lead time or, even better, decrease the total amount of time that it takes to make it.

The final boss of AI productivity is manipulating physical matter. This must come from rebuilding the industrial stack of humanity and there is no one fell swoop solution to this like humanoid robotics, because of how many individual production and high-level economic coordination problems will have to be solved.

The lowest hanging fruit in unlocking AI productivity in the physical economy is likely in decreasing lead time. If you can find a clever way to decrease non-value-adding time, while coupling it with a few other insights specific to the field of your choice, you will be instrumental in unlocking the future of our dreams.
