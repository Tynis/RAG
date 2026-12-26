function Message({ role, text }) {

  const isUser = role === "user";

  return (

    <div
      className={`w-full flex mb-6 ${
        isUser
          ? "justify-end"
          : "justify-start"
      }`}
    >

      <div
        className={`max-w-[70%] px-5 py-4 rounded-2xl shadow-lg whitespace-pre-wrap ${
          isUser
            ? "bg-[#3a3d41]"
            : "bg-[#2d2d30]"
        }`}
      >

        {text}

      </div>

    </div>
  );
}

export default Message;