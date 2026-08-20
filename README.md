# BOTEDGE Frontend

A frontend-only AI chat web app built with **Next.js App Router + React JSX + Tailwind CSS**. The UI is deliberately decoupled from any AI/backend provider so the API layer can be connected later without rebuilding the interface.

## Included in v0.5

- `.jsx` / `.js` only — no TypeScript source files.
- Responsive ChatGPT-inspired interface with light and dark mode.
- BOTEDGE blue accent: `#1576FF`.
- `public/botlogo.png` for the welcome state, sidebar and assistant avatar.
- Component-based chat, composer, voice, sidebar and state architecture.
- One attachment control with duplicate-file detection and an in-app toast.
- Image attachments show actual visual previews; document/file attachments use Lucide icons.
- File and pasted-text attachment cards use a consistent height in the composer and sent messages.
- Long pasted text becomes a compact **Pasted text** attachment instead of flooding the input.
- Clicking draft pasted text opens a large full-screen editor with enough vertical room for long content.
- Clicking a sent pasted-text attachment opens a modal; it can be copied or edited there.
- User messages have **Copy**, **Share** and **Edit** actions.
- Assistant responses have **Copy**, **Share** and **Retry** actions.
- Assistant responses use the BOTEDGE logo and an animated **Thinking** state.
- Browser voice dictation converts speech to text when supported.
- Dictation/voice waveforms are sound-reactive: they remain still during silence and shift from **right to left only when sound is detected**.
- Dedicated voice-chat button appears on the right of the composer when there is nothing to send.
- Recent chats are clickable and searchable.
- Each recent chat gets a **Delete** button on hover.
- Sidebar includes a **Clear chat history** action.
- Local conversation state is stored with `localStorage` until a backend is connected.
- Long/unbroken content wraps safely and does not break the layout.
- Composer auto-grows and is capped at approximately 11 lines; it also has a manual expand/collapse control.
- Central future API layer: `src/lib/api.js`.
- `/api-reference` documents the planned integration endpoints.

## Install

Node.js 18.18+ is required; Node 20+ is recommended.

```bash
npm install
npm run dev
```

Open:

```text
http://localhost:3000
```

## Packages

### Runtime

- `next` — App Router / application framework
- `react` + `react-dom` — UI runtime
- `tailwindcss` — styling
- `next-themes` — light/dark mode
- `lucide-react` — UI icons

### Development

- `postcss`
- `autoprefixer`
- `eslint`
- `eslint-config-next`

No WebGL or Three.js dependency is used.

## Voice dictation and sound-reactive waveform

The current dictation control uses the browser's `SpeechRecognition` / `webkitSpeechRecognition` API for text transcription. A separate Web Audio analyser reads microphone amplitude only for the waveform UI.

The waveform does **not** run a fake looping animation. New waveform values are added only when audio crosses a sound threshold, and the history shifts from right to left.

When the backend is ready, replace browser transcription with `transcribeAudio()` in:

```text
src/lib/api.js
```

## Attachment previews

`chat-workspace.jsx` prepares visual previews for image files. Small images use data URLs for the local prototype; larger images use object URLs to avoid overloading browser storage.

When the real upload API is connected, replace those temporary preview URLs with the permanent file URL returned by `uploadAttachment()`.

## Important backend files

```text
src/lib/api.js
src/app/api-reference/page.jsx
```

`src/lib/api.js` is the single integration layer for:

- chat messages / future streaming responses
- conversation history
- single-conversation fetch
- editing user messages
- deleting one conversation
- clearing chat history
- file uploads
- current user/profile
- voice sessions
- voice streaming
- optional backend speech-to-text transcription

All API functions are intentionally unconnected. Search the codebase for:

```text
API CONSUMPTION POINT
```

Those comments identify the intended backend hookup locations.

## Main component structure

```text
src/
├── app/
│   ├── api-reference/page.jsx
│   ├── chat/page.jsx
│   ├── globals.css
│   ├── layout.jsx
│   └── page.jsx
├── components/
│   ├── chat/
│   │   ├── chat-message.jsx
│   │   ├── chat-workspace.jsx
│   │   ├── prompt-composer.jsx
│   │   ├── sound-reactive-waveform.jsx
│   │   ├── voice-chat-panel.jsx
│   │   └── welcome-panel.jsx
│   ├── layout/
│   │   ├── app-shell.jsx
│   │   ├── sidebar.jsx
│   │   └── topbar.jsx
│   └── ui/
│       ├── theme-provider.jsx
│       └── theme-toggle.jsx
├── context/
│   └── chat-context.jsx
└── lib/
    ├── api.js
    └── mock-data.js
```

## Backend handoff notes

1. Replace local recent chats in `chat-context.jsx` with `fetchConversations()` / `fetchConversation()`.
2. Replace the local thinking placeholder and mock assistant response with `sendMessage()` and token streaming.
3. Upload files through `uploadAttachment()` and store the permanent attachment ID/URL returned by your backend.
4. Wire user-message edits to `updateMessage()`.
5. Wire per-chat deletion to `deleteConversation()` and the clear-history action to `clearConversationHistory()`.
6. Connect voice chat through `startVoiceSession()` and `streamVoiceAudio()`.
7. Replace browser dictation with `transcribeAudio()` if speech-to-text should run on your backend.
8. Add authentication and replace browser-only localStorage history with database-backed user history.

The frontend remains independent of any specific AI provider, database, authentication system or backend framework.

## v0.6 interface refinements

- Voice/dictation waveform now **always flows right-to-left**. Silence produces a subtle moving baseline, while microphone input creates the visible peaks.
- After roughly **20 seconds without detected sound**, dictation and voice chat show: “I can’t hear any sound. Are you still talking?” The message clears automatically when sound returns.
- User messages now use fully rounded bubbles and only expose **Copy** and **Edit** actions. User-message editing opens in a modal instead of editing inline.
- The welcome-screen “BOTEDGE AI” pill has been removed.
- The top bar now displays the **current local date** instead of “AI workspace”.
- The supplied `BOTEDGE.svg` / `BOTEDGE-1.svg` wordmarks are used for BOTEDGE brand text in the interface, with light/dark variants.
- Recent chats hydrate from localStorage without flashing demo content. v5/v4 local chat data is migrated into the v6 local-storage shape when available.
- The active conversation is also persisted locally so a refresh can return to the same chat.

> Backend handoff remains centralized in `src/lib/api.js`. The microphone meter and browser SpeechRecognition are still frontend prototype implementations and are explicitly marked for replacement by the final backend/audio provider.
