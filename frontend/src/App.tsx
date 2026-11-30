import { Link, NavLink, Navigate, Route, Routes } from 'react-router-dom';
import Apply from './pages/customer/Apply';
import MyApplication from './pages/customer/MyApplication';
import Track from './pages/customer/Track';
import CaseReview from './pages/employee/CaseReview';
import Login from './pages/employee/Login';
import Queue from './pages/employee/Queue';
import Home from './pages/Home';

const link = ({ isActive }: { isActive: boolean }) =>
  `rounded-lg px-3 py-1.5 text-sm font-medium ${isActive ? 'bg-slate-700 text-white' : 'text-blue-100 hover:bg-white/10'}`;

export default function App() {
  return (
    <div className="flex min-h-screen flex-col">
      <header className="border-b border-slate-800 bg-slate-950">
        <nav className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-3">
          <Link to="/" className="font-bold text-white">Example Bank <span className="text-xs font-normal text-blue-200">fictional</span></Link>
          <div className="flex gap-1">
            <NavLink to="/apply" className={link}>Apply</NavLink>
            <NavLink to="/track" className={link}>Track</NavLink>
            <NavLink to="/employee" className={link}>Employee</NavLink>
          </div>
        </nav>
      </header>
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/apply" element={<Apply />} />
          <Route path="/track" element={<Track />} />
          <Route path="/my" element={<MyApplication />} />
          <Route path="/employee" element={<Login />} />
          <Route path="/employee/cases" element={<Queue />} />
          <Route path="/employee/cases/:caseId" element={<CaseReview />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      <footer className="px-4 py-4 text-center text-xs text-slate-400">
        Prototype with synthetic data only. Not a real bank. AI suggests; people decide.
      </footer>
    </div>
  );
}
