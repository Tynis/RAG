import { useState, useRef } from "react";
import axios from "axios";

import Message from "./Message";

function ChatBox({

  messages,
  setMessages,
  saveConversation

}) {

  const [input, setInput] = useState("");

  const [loading, setLoading] = useState(false);

  // =========================
  // ABORT CONTROLLER
  // =========================

  const controllerRef = useRef(null);

  // =========================
  // STOP GENERATION
  // =========================

  const stopGeneration = () => {

    if (controllerRef.current) {

      controllerRef.current.abort();

      setLoading(false);
    }
  };

  // =========================
  // SEND MESSAGE
  // =========================

  const sendMessage = async () => {

    if (!input.trim()) return;

    const userMessage = {

      role: "user",
      text: input
    };

    const updatedMessages = [

      ...messages,
      userMessage
    ];

    setMessages(updatedMessages);

    const currentInput = input;

    setInput("");

    setLoading(true);

    // =========================
    // CREATE CONTROLLER
    // =========================

    const controller = new AbortController();

    controllerRef.current = controller;

    try {

      const response = await axios.post(

        "http://127.0.0.1:8000/chat",

        {
          message: currentInput
        },

        {
          signal: controller.signal
        }
      );

      const aiMessage = {

        role: "ai",

        text: response.data.response
      };

      const finalMessages = [

        ...updatedMessages,
        aiMessage
      ];

      setMessages(finalMessages);

      saveConversation(finalMessages);

    } catch (error) {

      // =========================
      // USER STOPPED
      // =========================

      if (

        error.name === "CanceledError"

        ||

        error.code === "ERR_CANCELED"
      ) {

        console.log("Generation stopped");
      }

      // =========================
      // REAL ERROR
      // =========================

      else {

        const errorMessage = {

          role: "ai",
          text: "Lỗi kết nối backend 😭"
        };

        const finalMessages = [

          ...updatedMessages,
          errorMessage
        ];

        setMessages(finalMessages);

        saveConversation(finalMessages);
      }
    }

    setLoading(false);
  };

  return (

    <div className="flex-1 flex flex-col">

      {/* HEADER */}

      <div className="h-[80px] border-b border-gray-700 flex items-center px-8 text-3xl font-bold">

        AI Career Assistant

      </div>

      {/* CHAT AREA */}

      <div className="flex-1 overflow-y-auto p-8">

        {messages.map((msg, index) => (

          <Message
            key={index}
            role={msg.role}
            text={msg.text}
          />

        ))}

        {/* LOADING */}

        {loading && (

          <div className="flex items-center gap-3 text-gray-400">

            <div
              className="
                w-5
                h-5
                border-2
                border-gray-500
                border-t-white
                rounded-full
                animate-spin
              "
            />

            <span>AI đang suy nghĩ...</span>

          </div>
        )}

      </div>

      {/* INPUT AREA */}

      <div className="p-6 border-t border-gray-700">

        <div className="flex gap-4">

          <input
            value={input}

            onChange={(e) => setInput(e.target.value)}

            placeholder="Nhập câu hỏi..."

            className="
              flex-1
              bg-[#2d2d30]
              text-white
              px-5
              py-4
              rounded-2xl
              outline-none
            "

            onKeyDown={(e) => {

              if (e.key === "Enter" && !loading) {

                sendMessage();
              }
            }}
          />

          {/* SEND BUTTON */}

          {!loading ? (

            <button
              onClick={sendMessage}

              className="
                bg-gray-600
                hover:bg-gray-500
                px-8
                rounded-2xl
                text-white
                font-semibold
              "
            >

              Gửi

            </button>

          ) : (

            <button
              onClick={stopGeneration}

              className="
                bg-red-600
                hover:bg-red-500
                px-8
                rounded-2xl
                text-white
                font-semibold
              "
            >

              Dừng

            </button>
          )}

        </div>

      </div>

    </div>
  );
}

export default ChatBox;