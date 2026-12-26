import { useRef, useState } from "react";
import api from "./services/api";
import "./App.css";
import axios from "axios";

function App() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [reportsGenerated, setReportsGenerated] = useState(0);
  const [processingStatus, setProcessingStatus] = useState("Ready");
  const [isDragging, setIsDragging] = useState(false);
  
  function validateFiles(files: File[]): File[] {

    const nonEmptyFiles = files.filter((file) => file.size > 0);

    const validFiles = nonEmptyFiles.filter((file) =>
          /\.(csv|xlsx)$/i.test(file.name)
        );

    const uniqueFiles = validFiles.filter(
      (file, index, self) =>
        index === self.findIndex((item) => item.name === file.name)
    );

    if (nonEmptyFiles.length !== files.length) {
      setError("Empty files were removed. Please select non-empty files.");
    } else if (validFiles.length !== nonEmptyFiles.length) {
      setError("Only CSV and Excel (.xlsx) files are allowed.");
    } else {
      setError("");
    }

    return uniqueFiles;
  }

  function handleFileChange(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const files = Array.from(event.target.files || []);
    setSelectedFiles(validateFiles(files));
  }

  function handleDragOver(event: React.DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setIsDragging(true);
  }

  function handleDragLeave(event: React.DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setIsDragging(false);
  }

  function handleDrop(event: React.DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setIsDragging(false);

    const files = Array.from(event.dataTransfer.files);
    setSelectedFiles(validateFiles(files));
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

  function downloadReport(data: Blob, contentType: string) {
    const blob = new Blob([data], {
      type: contentType,
    });

    const downloadUrl = window.URL.createObjectURL(blob);

    const link = document.createElement("a");
    link.href = downloadUrl;
    link.download = "sales_report.xlsx";

    document.body.appendChild(link);
    link.click();

    link.remove();
    window.URL.revokeObjectURL(downloadUrl);
  }

  async function handleUpload() {
    if (selectedFiles.length === 0) {
      setError("Please select at least one file.");
      return;
    }

    setIsProcessing(true);
    setProcessingStatus("Processing");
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

      const contentType =
        typeof response.headers["content-type"] === "string"
          ? response.headers["content-type"]
          : "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";

      downloadReport(response.data, contentType);
     
      setSuccess("Your sales report was generated and downloaded successfully!");
      setReportsGenerated((count) => count + 1);
      setProcessingStatus("Completed");
    } catch (err: unknown) {
      console.error("Upload failed:", err);

      let message = "Failed to process sales files. Please try again.";

      if (axios.isAxiosError(err) && err.response) {
        const responseData = err.response.data;

         if (responseData instanceof Blob) {
          try {
            const errorData = JSON.parse(await responseData.text());
            message = errorData.detail || message;
          } catch {
            // Keep the default error message if parsing fails.
          }
        } else if (responseData?.detail) {
          message = responseData.detail;
        }
      }

      setError(message);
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
          <a href="#dashboard" className="active">Dashboard</a>
          <a href="#upload-files">Upload Files</a>
          <a href="#about">About</a>
        </nav>
      </aside>

      <main className="main-content" id="dashboard">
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

        <section className="upload-section" id="upload-files">
          <h2>Start a new report</h2>
          <p>Upload your sales CSV or Excel files to get started.</p>
          <div
            className={`drop-zone ${isDragging ? "dragging" : ""}`}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
          >
            <div className="drop-instructions">
              <p>Drag and drop your sales files here</p>
              <span>or use the button below to browse files</span>
              <small>Supported formats: CSV and Excel (.xlsx)</small>
            </div>
          </div>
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
        <section className="about-section" id="about">
          <h2>About Sales Report Cleaner</h2>

          <p>
            Sales Report Cleaner is a web-based application that
            helps users clean, process, and analyze sales data
            from CSV and Excel files.
          </p>

          <h3>Key Features</h3>
          <ul>
            <li>Upload multiple CSV and Excel files.</li>
            <li>Automatically clean and standardize sales data.</li>
            <li>Remove duplicate records and identify missing values.</li>
            <li>Generate sales summaries and Excel reports.</li>
            <li>Download formatted reports.</li>
          </ul>

          <h3>Technologies Used</h3>
          <ul>
            <li>Python and Pandas</li>
            <li>FastAPI</li>
            <li>React and TypeScript</li>
            <li>Axios</li>
            <li>OpenPyXL</li>
          </ul>
        </section>
      </main>
    </div>
  );
}

export default App;
