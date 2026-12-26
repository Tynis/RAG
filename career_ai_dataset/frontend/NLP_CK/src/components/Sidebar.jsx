import { Plus } from "lucide-react";

function Sidebar({

  conversations,
  newChat,
  loadConversation

}) {

  return (

    <div className="w-[300px] bg-[#252526] border-r border-gray-700 p-5 flex flex-col">

      {/* TITLE */}

      <h1 className="text-2xl font-bold mb-5">

        AI Career

      </h1>

      {/* NEW CHAT */}

      <button
        onClick={newChat}

        className="
          flex
          items-center
          gap-2
          bg-[#2d2d30]
          hover:bg-[#3a3d41]
          transition
          p-4
          rounded-xl
          mb-6
        "
      >

        <Plus size={18} />

        <span>Cuộc trò chuyện mới</span>

      </button>

      {/* HISTORY */}

      <div className="space-y-3 overflow-y-auto">

        {conversations.map((chat) => (

          <div
            key={chat.id}

            onClick={() => loadConversation(chat)}

            className="
              bg-[#2d2d30]
              p-4
              rounded-xl
              cursor-pointer
              hover:bg-[#3a3d41]
              transition
            "
          >

            <p className="text-sm text-gray-200 line-clamp-2">

              {chat.title}

            </p>

          </div>

        ))}

      </div>

    </div>
  );
}

export default Sidebar;