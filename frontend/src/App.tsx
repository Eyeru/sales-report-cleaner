import { useRef, useState } from "react";
import api from "./services/api";
import "./App.css";

function App() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [reportsGenerated, setReportsGenerated] = useState(0);
  const [processingStatus, setProcessingStatus] = useState("Ready");
  
  function handleFileChange(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const files = Array.from(event.target.files || []);
    setSelectedFiles(files);
  }
  function removeFile(indexToRemove: number) {
    setSelectedFiles((currentFiles) => {
      const remainingFiles = currentFiles.filter(
        (_, index) => index !== indexToRemove
      );

      if (remainingFiles.length === 0 && fileInputRef.current) {
        fileInputRef.current.value = "";
      }

      return remainingFiles;
    });
  }

  function clearFiles() {
    setSelectedFiles([]);
    setError("");
    setSuccess("");

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  }

  async function handleUpload() {
    if (selectedFiles.length === 0) {
      setError("Please select at least one file.");
      return;
    }

    setIsProcessing(true);
    setProcessingStatus("Processing...");
    setError("");
    setSuccess("");

    const formData = new FormData();

    selectedFiles.forEach((file) => {
      formData.append("files", file);
    });

    try {
      const response = await api.post(
        "/process-sales",
        formData,
        {
          responseType: "blob",
        }
      );

      const blob = new Blob([response.data], {
        type:
          typeof response.headers["content-type"] === "string"
            ? response.headers["content-type"]
            : "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      });

      const downloadUrl = window.URL.createObjectURL(blob);

      const link = document.createElement("a");
      link.href = downloadUrl;
      link.download = "sales_report.xlsx";

      document.body.appendChild(link);
      link.click();

      link.remove();
      window.URL.revokeObjectURL(downloadUrl);
      setSuccess("Your sales report was generated and downloaded successfully!");
      setReportsGenerated((count) => count + 1);
      setProcessingStatus("Completed");
    } catch (err) {
      console.error("Upload failed:", err);
      setError("Failed to process sales files. Please try again.");
      setProcessingStatus("Failed");
    } finally {
      setIsProcessing(false);
    }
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
            <p>{selectedFiles.length}</p>
          </div>

          <div className="dashboard-card">
            <h3>Reports Generated</h3>
            <p>{reportsGenerated}</p>
          </div>

          <div className="dashboard-card">
            <h3>Processing Status</h3>
            <p className={`status-${processingStatus.toLowerCase()}`}>
              {processingStatus}
            </p>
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

          <button 
            onClick={() => fileInputRef.current?.click()}
            disabled={isProcessing}
          >
            Upload Sales Files
          </button>

          <button
            onClick={handleUpload}
            disabled={isProcessing || selectedFiles.length === 0}
          >
            {isProcessing ? "Processing..." : "Generate Sales Report"}
          </button>

          {isProcessing && (
            <p className="processing-message" role="status">
              Processing your sales files. Please wait...
            </p>
          )}

          {success && (
            <p className="success-message" role="status">
              {success}
            </p>
          )}

          {error && <p className="error-message">{error}</p>}

          {selectedFiles.length > 0 && (
            <div className="selected-files">
              <h3>Selected Files ({selectedFiles.length})</h3>

              {selectedFiles.map((file, index) => (
                <div className="file-item" key={`${file.name}-${index}`}>
                  <span>{file.name}</span>

                  <button
                    onClick={() => removeFile(index)}
                    disabled={isProcessing}
                  >
                    Remove
                  </button>
                </div>
              ))}

              <button onClick={clearFiles} disabled={isProcessing}>
                Clear All
              </button>
            </div>
          )}

        </section>
      </main>
    </div>
  );
}

export default App;
