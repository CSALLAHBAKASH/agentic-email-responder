import { BrowserRouter, Routes, Route } from 'react-router-dom';
import InboxList from './components/InboxList';
import EmailDetail from './pages/EmailDetail';

export default function App() {
  return (
    <BrowserRouter>
      <div className="max-w-2xl mx-auto">
        <h1 className="text-xl font-semibold px-6 py-4 border-b">Agentic Email Responder</h1>
        <Routes>
          <Route path="/" element={<InboxList />} />
          <Route path="/emails/:id" element={<EmailDetail />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}
