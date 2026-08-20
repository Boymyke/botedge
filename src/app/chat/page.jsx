import { AppShell } from "@/components/layout/app-shell";
import { ChatWorkspace } from "@/components/chat/chat-workspace";
import { ChatProvider } from "@/context/chat-context";

export default function ChatPage() {
  return (
    <ChatProvider>
      <AppShell>
        <ChatWorkspace />
      </AppShell>
    </ChatProvider>
  );
}
