import { useRef, useState } from "react";
import "./App.css";

function App() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);

  function handleFileChange(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const files = Array.from(event.target.files || []);
    setSelectedFiles(files);
  }
  return (
    <div className="app">
      <aside className="sidebar">
        <h2>Sales Cleaner</h2>

        <nav>
          <a href="#" className="active">Dashboard</a>
          <a href="#">Upload Files</a>
          <a href="#">Reports</a>
        </nav>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <h1>Dashboard</h1>
          <span>Sales Report Cleaner</span>
        </header>

        <section className="welcome">
          <h2>Welcome to Sales Report Cleaner</h2>
          <p>
            Clean, analyze, and transform your sales data
            into meaningful reports.
          </p>
        </section>

        <section className="dashboard-cards">
          <div className="dashboard-card">
            <h3>Files Uploaded</h3>
            <p>0</p>
          </div>

          <div className="dashboard-card">
            <h3>Reports Generated</h3>
            <p>0</p>
          </div>

          <div className="dashboard-card">
            <h3>Processing Status</h3>
            <p>Ready</p>
          </div>
        </section>

        <section className="upload-section">
          <h2>Start a new report</h2>
          <p>Upload your sales CSV or Excel files to get started.</p>

          <input
            type="file"
            accept=".csv,.xlsx"
            multiple
            hidden
            ref={fileInputRef}
            onChange={handleFileChange}
          />

          <button onClick={() => fileInputRef.current?.click()}>
            Upload Sales Files
          </button>

          {selectedFiles.length > 0 && (
            <div className="selected-files">
              <h3>Selected Files</h3>
              <ul>
                {selectedFiles.map((file, index) => (
                  <li key={index}>{file.name}</li>
                ))}
              </ul>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;
