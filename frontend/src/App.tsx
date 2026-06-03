import ChatInterface from "./components/ChatInterface";
import FileUpload from "./components/FileUpload";

export default function App() {
  return (
    <div className="flex h-screen bg-gray-950 text-gray-100 p-4 gap-4">
      <div className="w-80 flex-shrink-0">
        <FileUpload />
      </div>
      <div className="flex-1 min-w-0">
        <ChatInterface />
      </div>
    </div>
  );
}
