export const initialConversations = [
  {
    id: "c1",
    title: "Landing page structure",
    preview: "Plan the hierarchy for a conversion page",
    updatedAt: "Today",
  },
  {
    id: "c2",
    title: "Product launch ideas",
    preview: "Generate launch angles for a SaaS product",
    updatedAt: "Today",
  },
  {
    id: "c3",
    title: "Rewrite project summary",
    preview: "Make this product summary more concise",
    updatedAt: "Yesterday",
  },
];

export const initialMessages = {
  c1: [
    {
      id: "m1",
      role: "user",
      content: "Help me structure a conversion-focused landing page for a new AI product.",
      createdAt: new Date().toISOString(),
      attachments: [],
    },
    {
      id: "m2",
      role: "assistant",
      content: "Start with a sharp value proposition, then build trust with proof, explain the workflow, show the strongest use cases, remove objections, and finish with one clear call to action.",
      createdAt: new Date().toISOString(),
      attachments: [],
    },
  ],
  c2: [
    {
      id: "m3",
      role: "user",
      content: "Give me three launch angles for an AI SaaS product.",
      createdAt: new Date().toISOString(),
      attachments: [],
    },
  ],
  c3: [],
};

export const suggestions = [
  {
    eyebrow: "Build",
    title: "Plan a product feature",
    description: "Turn an idea into a clear build plan",
    prompt: "Help me turn a product idea into a clear feature plan.",
  },
  {
    eyebrow: "Create",
    title: "Write sharper content",
    description: "Improve clarity, tone and conversion",
    prompt: "Help me rewrite a piece of content so it is clearer and more persuasive.",
  },
  {
    eyebrow: "Think",
    title: "Break down a problem",
    description: "Start with a ready-made prompt",
    prompt: "Help me think through a difficult problem step by step.",
  },
];
