import { useEffect } from "react";

function App() {
  useEffect(() => {
    window.location.replace("/blog");
  }, []);

  return null;
}

export default App;
