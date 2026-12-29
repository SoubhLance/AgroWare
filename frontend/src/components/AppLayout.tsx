import { Outlet } from "react-router-dom";
import Navbar from "./Navbar";
import AgroBot from "./AgroBot";

const AppLayout = () => {
  return (
    <div className="min-h-screen bg-background">
      <Navbar />
      <main className="pt-16 md:pt-20 pb-20 md:pb-8 px-4 md:px-6 max-w-7xl mx-auto">
        <Outlet />
      </main>
      <AgroBot />
    </div>
  );
};

export default AppLayout;
