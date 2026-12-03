"""The client's profile and competency descriptors, as supplied.

Source: "Profile descriptor" document, linked from slide 48 of the Phase 2
deck ("New project Report - Priority before Dec").

**The text is verbatim.** It carries the client's own wording and their own
slips -- "Your are a tech expert", "demostrate", "if differents vocations",
"you can working on" -- and none of them have been quietly corrected here.
This is student-facing copy; changing a word without being asked is how a
report ends up saying something the client never approved. The known slips
are listed at the bottom so they can be fixed on purpose, in one go, by
whoever owns the words.

Competencies are matched by NAME, not by code, because the document renames
most of them. Each entry therefore lists every name it should attach to: the
document's name first, then the name the platform is using today. A
competency that matches none of them is reported and left alone rather than
guessed at.
"""

# number -> (document's profile name, descriptor)
#
# The numbers are the document's own 1-8 and line up with Profile.number.
# Five of the eight are named differently on the platform; the number is what
# ties them together, and the loader prints both names so the pairing can be
# checked rather than trusted.
PROFILE_DESCRIPTORS = {
    1: ('Tech Explorer',
        "Your are a tech expert who's strength lies in exploring and applying "
        "technology to build functional prototype to improve them"),
    2: ('Research & Data Wiz',
        "Your are a true data detective who investigates the right questions, "
        "uses the right tools to test and find answers that help improve your "
        "solutions."),
    3: ('Entrepreneur',
        "You have an strong eye for identifying opportunities and know how to "
        "apply skills in real life to create value in society and developing "
        "things systematically."),
    4: ('Creative Innovator',
        "Your a creative genius and your strength lies in improving relevant "
        "solutions with the right ideas, tools, feedback and collaboration"),
    5: ('Skilled Maker',
        "Your strength lies in hands-on making, using tools and materials "
        "efficiently and translating ideas into real life prototypes. You are "
        "a hand magician who makes ideas come alive!"),
    6: ('Responsible Digital Citizen',
        "Your strength lies in responsible usage, you are the moral digital "
        "compass of your team, guiding them through the right and wrong "
        "practices in digital usage."),
    7: ('Civic Leader',
        "Your have strong elements of a responsible leader, who works with "
        "the team and is also their guiding voice. You make sure to be "
        "responsible in your usage of digital tools, materials and are aware "
        "of the world around you."),
    8: ('Powerful Communicator',
        "You have strong communicative skills and use digital tools or other "
        "ways to explain ideas with clarity and details keeping the audience "
        "in mind."),
}

# Each entry:
#   'code'    the document's own code, for reading the loader's output
#   'names'   every competency name this should attach to, document name
#             first, then the names the platform uses today
#   'question', 'needs_improvement', 'developing', 'proficient'
COMPETENCY_DESCRIPTORS = [
    {
        'code': 'SP1.C1',
        'names': ['Tool Selection & Use', 'Tool Usage'],
        'question': 'Tool Selection & Use: How well do you handle the tools '
                    'and equipment needed for different activities?',
        'needs_improvement':
            'You need to work on identifying the right tools for a task and '
            'using them correctly and safely, with guidance and supervision.',
        'developing':
            'You identify some relevant tools and use them mostly correctly, '
            'but you need to work on avoiding errors.',
        'proficient':
            'You can identify the right tools for a task and use them '
            'correctly and safely without prompting.',
    },
    {
        'code': 'SP1.C2',
        'names': ['Task Planning'],
        'question': 'Task Planning: How well do you plan and organise the '
                    'steps needed to complete a task?',
        'needs_improvement':
            'You need to work on identifying the steps needed for a task, '
            'planning them in a clear order, and estimating the time '
            'required.',
        'developing':
            'You follow a step-by-step process with some support and create a '
            'basic time plan, but you need to work on following it '
            'consistently.',
        'proficient':
            'You can independently follow a suitable step-by-step process and '
            'create and stick to a realistic time plan.',
    },
    {
        'code': 'SP1.C3',
        'names': ['Materials & Equipment Care', 'Tool Maintenance'],
        'question': 'Materials & Equipment Care: How well do you use, care '
                    'for, and maintain materials and equipment?',
        'needs_improvement':
            'You need to work on identifying the steps required to keep '
            'materials and equipment ready and following safety rules '
            'consistently.',
        'developing':
            'You describe most steps for maintaining materials and equipment '
            'and usually follow safety rules, but you need to avoid '
            'occasional lapses.',
        'proficient':
            'You can clearly describe and follow the steps needed to keep '
            'materials and equipment ready, while consistently following '
            'safety rules without reminders.',
    },
    {
        'code': 'SP2.C1',
        'names': ['Vocational Awareness', 'Vocation in World of Work'],
        'question': 'Vocational Awareness: How aware are you of the '
                    'importance if differents vocations in domains?',
        'needs_improvement':
            'You need to work on understanding why a vocation is important '
            'and expressing your personal interest in it.',
        'developing':
            'You understand why the vocation is important and identify a '
            'general interest in it, but you need to explain your thoughts in '
            'more detail.',
        'proficient':
            'You understand why the vocation matters in the world around you '
            'and describe specifically what interests you about it.',
    },
    {
        'code': 'SP2.C2',
        'names': ['Applying Prior Knowledge', 'Skill Application'],
        'question': 'Applying Prior Knowledge: How well do you apply the '
                    'skills and knowledge you have learned?',
        'needs_improvement':
            'You need to work on connecting your prior knowledge and skills '
            'to the task you are completing.',
        'developing':
            'You connect how some of your prior knowledge and skills helped '
            'you complete the task, you can working on doing them without '
            'prompting.',
        'proficient':
            'You can clearly connect how you applied your prior knowledge and '
            'skills to complete the task.',
    },
    {
        'code': 'SP2.C3',
        'names': ['Evaluating Products', 'Quality & Quantity Evaluation'],
        'question': 'Evaluating Products: Are you able to estimate and '
                    'calculate the cost and quantity of products and '
                    'materials appropriately?',
        'needs_improvement':
            'You need to work on identifying criteria to judge both the '
            'quality and quantity of products, with less support.',
        'developing':
            'You identify suitable criteria for judging the quality and '
            'quantity of products, but you need to work on doing this '
            'independently.',
        'proficient':
            'You can independently identify clear and relevant criteria for '
            'evaluating both the quality and quantity of products.',
    },
    {
        'code': 'SP3.C1',
        'names': ['Work Values', 'Values in Work'],
        'question': 'Work Values: How much attention to detail, persistence, '
                    'curiosity, creativity, empathy, teamwork, willingness to '
                    'do physical work and such essential skills do you '
                    'demostrate?',
        'needs_improvement':
            'You need to work on observing carefully, asking questions, '
            'working respectfully with others, and persisting when tasks '
            'become difficult.',
        'developing':
            'You demonstrate these values and skills in many situations, but '
            'you need to practise applying them more consistently.',
        'proficient':
            'You consistently observe carefully, ask relevant questions, '
            'respect everyone regardless of gender, plan and help your peers, '
            'improve your work processes, and participate fully in physical '
            'tasks.',
    },
    {
        'code': 'SP4.C1',
        'names': ['Applying Skills at Home', 'Application in Home'],
        'question': 'Applying Skills at Home: How well do you apply the '
                    'skills and knowledge you have learned to tasks at home?',
        'needs_improvement':
            'You need to work on identifying how the skills and knowledge you '
            'have learned can be used at home.',
        'developing':
            'You identify some situations at home where your skills and '
            'knowledge may be useful, you can work on how to do it without '
            'support.',
        'proficient':
            'You independently identify clear and relevant ways to use your '
            'skills and knowledge at home.',
    },
    {
        'code': 'SP5.C1',
        'names': ['Creative Ideation', 'Ideation'],
        'question': 'Creative Ideation: How well do you come up with '
                    'different creative, practical solutions to solve '
                    'real-world problems?',
        'needs_improvement':
            'You need to work on connecting your ideas to user needs, '
            'generating a range of ideas, and choosing an idea using the '
            'given criteria.',
        'developing':
            'You generate different ideas through brainstorming. You need to '
            'work on connecting ideas to user needs, and select an idea using '
            'some of the given criteria to make more relevant solutions.',
        'proficient':
            'You clearly explain how your solution addresses user needs, '
            'generate a range of ideas without judging them too early, and '
            'select the best idea using the given quality criteria.',
    },
    {
        'code': 'SP5.C2',
        'names': ['Prototyping & Iteration', 'Prototype & Improvement'],
        'question': 'Prototyping & Iteration: How well do you build, test, '
                    'and improve a prototype using feedback?',
        'needs_improvement':
            'You need to work on building a model that clearly demonstrates '
            'its outputs and functionality, and gathering feedback from '
            'mentors or peers.',
        'developing':
            'You build model that demonstrates some basic outputs and '
            'functionality, you need to work on gathering feedback from '
            'mentors or peers to improve it.',
        'proficient':
            'You build a model that clearly demonstrates its basic outputs '
            'and functionality, gather feedback from mentors or peers, and '
            'suggest a meaningful improvement.',
    },
    {
        'code': 'SP6.C1',
        'names': ['Smart Systems'],
        'question': 'Smart Systems: How aware are you of using various smart '
                    'system like sensors, inputs, or automation tools in your '
                    'prototype?',
        'needs_improvement':
            'You need to work on understanding smart systems and applying '
            'them to your project.',
        'developing':
            'You apply basic smart-system concepts to your project with some '
            'guidance. You can work on doing it more independently',
        'proficient':
            'You effectively apply smart-system concepts to your project.',
    },
    {
        'code': 'SP6.C2',
        'names': ['Data & AI', 'Ai Proficiency'],
        'question': 'Data & AI: How well do you use AI to support different '
                    'steps in project?',
        'needs_improvement':
            'You need to work on identifying everyday uses of AI and '
            'exploring how AI can be used during your project journey.',
        'developing':
            'You can identify several common uses of AI in daily life and '
            'describe how AI has been used in your project. You can work on '
            'understanding how to use AI for more specific tasks.',
        'proficient':
            'You clearly explain common uses of AI in everyday life and '
            'describe multiple ways technology can be used in your project.',
    },
    {
        'code': 'SP6.C3',
        'names': ['Tech Integration', 'Emerging Tech in Prototype'],
        'question': 'Tech Integration: How aware are you of emerging '
                    'technologies and how well do you use them in develop a '
                    'working prototype?',
        'needs_improvement':
            'You need to work on identifying relevant technology components '
            'for your prototype and becoming familiar with tools and '
            'platforms used in the domain.',
        'developing':
            'You suggest very few technology component for your prototype. '
            'You can work on identifying some more tools or platforms used in '
            'the domain.',
        'proficient':
            'You suggest relevant technology components for your prototype '
            'and demonstrate awareness of current tools and platforms used in '
            'the domain.',
    },
    {
        'code': 'SP7.C1',
        'names': ['Digital Documentation Tools', 'Digital Tool Usage'],
        'question': 'Digital Documentation Tools: How effectively to you use '
                    'digital tools for research, communication, and '
                    'presentations?',
        'needs_improvement':
            'You need to work on using digital presentation tools and '
            'becoming familiar with digital tools relevant to your project '
            'domain.',
        'developing':
            'You use basic digital presentation tools, such as slides or '
            'PowerPoint, to document parts of your project and solution. You '
            'need to continue developing your digital skills.',
        'proficient':
            'You use digital presentation tools to document your complete '
            'project journey and solution, and demonstrate a solid working '
            'knowledge of relevant digital tools.',
    },
    {
        'code': 'SP7.C2',
        'names': ['Digital Media Literacy & Ethics', 'Digital Ethics'],
        'question': 'Digital Media Literacy & Ethics: How responsibly do you '
                    'use digital media and check for credibility, bias, '
                    'misleading information, and AI-generated content?',
        'needs_improvement':
            'You need to work on using digital information safely and '
            'ethically, following rules about plagiarism, copyright and '
            'credits, and identifying reliable sources.',
        'developing':
            'You follow basic rules for safe and ethical digital use and need '
            'to work on being able to distinguish between some reliable and '
            'unreliable information with support.',
        'proficient':
            'You effectively distinguish reliable from unreliable digital '
            'information and consistently follow rules for safe and ethical '
            'digital use, including plagiarism, copyright and giving credit.',
    },
]

# Slips in the supplied copy, left in place on purpose. Every one of these is
# student-facing, so they are worth fixing -- but by the person who owns the
# words, not silently here.
KNOWN_TYPOS = [
    ('Profile 1', '"Your are a tech expert" — should read "You are"'),
    ('Profile 2', '"Your are a true data detective" — should read "You are"'),
    ('Profile 3', '"You have an strong eye" — should read "a strong eye"'),
    ('Profile 4', '"Your a creative genius" — should read "You are a"'),
    ('Profile 7', '"Your have strong elements" — should read "You have"'),
    ('SP2.C1', '"the importance if differents vocations" — should read '
               '"of different vocations"'),
    ('SP2.C2', '"you can working on doing them" — should read "you can work '
               'on"'),
    ('SP3.C1', '"such essential skills do you demostrate?" — should read '
               '"demonstrate"'),
    ('SP5.C2', '"You build model that demonstrates" — should read "You build '
               'a model"'),
    ('SP6.C3', '"You suggest very few technology component" — should read '
               '"components"'),
    ('SP7.C1', '"How effectively to you use digital tools" — should read "do '
               'you use"'),
]
