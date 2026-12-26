import { useEffect, useState } from "react";

import Sidebar from "./components/Sidebar";
import ChatBox from "./components/ChatBox";

function App() {

  // =========================
  // LOAD FROM LOCALSTORAGE
  // =========================

  const [conversations, setConversations] = useState(() => {

    const saved = localStorage.getItem("conversations");

    return saved
      ? JSON.parse(saved)
      : [];
  });

  // =========================
  // CURRENT CHAT
  // =========================

  const [messages, setMessages] = useState([]);

  // =========================
  // CURRENT CHAT ID
  // =========================

  const [currentChatId, setCurrentChatId] = useState(null);

  // =========================
  // AUTO SAVE
  // =========================

  useEffect(() => {

    localStorage.setItem(

      "conversations",

      JSON.stringify(conversations)
    );

  }, [conversations]);

  // =========================
  // NEW CHAT
  // =========================

  const newChat = () => {

    setMessages([]);

    setCurrentChatId(null);
  };

  // =========================
  // SAVE CONVERSATION
  // =========================

  const saveConversation = (newMessages) => {

    if (newMessages.length === 0) return;

    const title = newMessages[0].text;

    // UPDATE EXISTING

    if (currentChatId !== null) {

      const updated = conversations.map(chat =>

        chat.id === currentChatId

          ? {
              ...chat,
              messages: newMessages
            }

          : chat
      );

      setConversations(updated);

      return;
    }

    // CREATE NEW

    const newConversation = {

      id: Date.now(),

      title,

      messages: newMessages
    };

    setConversations(prev => [

      newConversation,
      ...prev
    ]);

    setCurrentChatId(newConversation.id);
  };

  // =========================
  // LOAD CONVERSATION
  // =========================

  const loadConversation = (chat) => {

    setMessages(chat.messages);

    setCurrentChatId(chat.id);
  };

  return (

    <div className="w-screen h-screen flex bg-[#1e1e1e]">

      <Sidebar

        conversations={conversations}

        newChat={newChat}

        loadConversation={loadConversation}
      />

      <ChatBox

        messages={messages}

        setMessages={setMessages}

        saveConversation={saveConversation}
      />

    </div>
  );
}

export default App;