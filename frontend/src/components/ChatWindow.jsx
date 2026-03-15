import MessageCard from "./MessageCard.jsx";

export default function ChatWindow({ messages, onRegenerate, loading }) {
  if (messages.length === 0) return null;

  return (
    <div className="chat-window">
      {messages.map((msg, idx) => (
        <MessageCard
          key={idx}
          dm={msg.dm}
          messageType={msg.message_type}
          tone={msg.tone}
          onRegenerate={onRegenerate}
          loading={loading}
        />
      ))}
    </div>
  );
}
