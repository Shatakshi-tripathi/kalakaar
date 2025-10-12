// import { useState } from "react";
// import { Mic, Image as ImageIcon, Wand2, Share2, LogOut } from "lucide-react";
// import { Button } from "@/components/ui/button";
// import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
// import { toast } from "sonner";
// import { useNavigate } from "react-router-dom";

// const Studio = () => {
//   const navigate = useNavigate();
//   const [isRecording, setIsRecording] = useState(false);
//   const [selectedImage, setSelectedImage] = useState<File | null>(null);
//   const [generatedContent, setGeneratedContent] = useState("");

//   const handleStartRecording = () => {
//     setIsRecording(true);
//     toast.success("Recording started!");
//     // Simulate recording stop after 3 seconds
//     setTimeout(() => {
//       setIsRecording(false);
//       toast.info("Recording stopped");
//     }, 3000);
//   };

//   const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
//     const file = e.target.files?.[0];
//     if (file) {
//       setSelectedImage(file);
//       toast.success("Image uploaded successfully!");
//     }
//   };

//   const handleGenerateContent = () => {
//     toast.info("Generating content...");
//     setTimeout(() => {
//       setGeneratedContent(
//         "🌟 Discover the artistry of handcrafted jewelry! Each piece tells a unique story, blending traditional Punjabi craftsmanship with modern elegance. Perfect for special occasions or everyday wear. ✨\n\n#HandmadeJewelry #ArtisanCraft #PunjabiCrafts"
//       );
//       toast.success("Content generated!");
//     }, 2000);
//   };

//   const handleLogout = () => {
//     toast.success("Logged out successfully");
//     navigate("/");
//   };

//   return (
//     <div className="min-h-screen bg-background">
//       {/* Header */}
//       <header className="border-b bg-card/50 backdrop-blur-sm sticky top-0 z-10">
//         <div className="container mx-auto px-4 py-4 flex items-center justify-between">
//           <div className="flex items-center gap-3">
//             <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center">
//               <span className="text-white text-xl">⭐</span>
//             </div>
//             <div>
//               <h1 className="text-xl font-bold bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
//                 Kalakaar AI
//               </h1>
//               <p className="text-xs text-muted-foreground">Content Creation Studio</p>
//             </div>
//           </div>
//           <div className="flex items-center gap-3">
//             <Button variant="outline" className="gap-2">
//               <Share2 className="w-4 h-4" />
//               Share Content
//             </Button>
//             <Button variant="ghost" className="gap-2" onClick={handleLogout}>
//               <LogOut className="w-4 h-4" />
//               Logout
//             </Button>
//           </div>
//         </div>
//       </header>

//       <div className="container mx-auto px-4 py-8">
//         {/* Hero Section */}
//         <div className="mb-8 text-center">
//           <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary/10 rounded-full mb-4">
//             <Wand2 className="w-4 h-4 text-primary" />
//             <span className="text-sm font-medium text-primary">Advanced AI translates to perfect English</span>
//           </div>
//           <h2 className="text-3xl md:text-4xl font-bold mb-2">Create Your Content</h2>
//           <p className="text-muted-foreground max-w-2xl mx-auto">
//             Transform your Punjabi product descriptions into professional English content in three simple steps
//           </p>
//         </div>

//         <div className="grid md:grid-cols-2 gap-6 max-w-5xl mx-auto">
//           {/* Step 1: Record Audio */}
//           <Card className="border-2 hover:border-primary/50 transition-all hover:shadow-lg">
//             <CardHeader>
//               <div className="flex items-start justify-between">
//                 <div>
//                   <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-primary to-secondary flex items-center justify-center mb-3">
//                     <Mic className="w-6 h-6 text-white" />
//                   </div>
//                   <CardTitle className="text-xl mb-2">Step 1: Record Audio</CardTitle>
//                   <CardDescription>
//                     Describe your product in Punjabi. Speak naturally and clearly.
//                   </CardDescription>
//                 </div>
//               </div>
//             </CardHeader>
//             <CardContent>
//               <div className="space-y-4">
//                 <div className={`aspect-video rounded-lg flex flex-col items-center justify-center transition-all ${
//                   isRecording 
//                     ? 'bg-gradient-to-br from-primary/20 to-secondary/20 border-2 border-primary animate-pulse' 
//                     : 'bg-muted border-2 border-dashed border-muted-foreground/20'
//                 }`}>
//                   <Mic className={`w-12 h-12 mb-3 ${isRecording ? 'text-primary' : 'text-muted-foreground'}`} />
//                   <p className="text-sm text-muted-foreground">
//                     {isRecording ? "Recording in progress..." : "Click below to start"}
//                   </p>
//                 </div>
//                 <Button
//                   onClick={handleStartRecording}
//                   disabled={isRecording}
//                   className="w-full h-12 bg-gradient-to-r from-primary to-secondary hover:opacity-90 text-white font-medium"
//                 >
//                   {isRecording ? "Recording..." : "🎤 Start Recording"}
//                 </Button>
//               </div>
//             </CardContent>
//           </Card>

//           {/* Step 2: Add Product Photo */}
//           <Card className="border-2 hover:border-secondary/50 transition-all hover:shadow-lg">
//             <CardHeader>
//               <div className="flex items-start justify-between">
//                 <div>
//                   <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-secondary to-accent flex items-center justify-center mb-3">
//                     <ImageIcon className="w-6 h-6 text-white" />
//                   </div>
//                   <CardTitle className="text-xl mb-2">Step 2: Add Product Photo</CardTitle>
//                   <CardDescription>
//                     Upload a photo of your product for social media posts (Optional)
//                   </CardDescription>
//                 </div>
//               </div>
//             </CardHeader>
//             <CardContent>
//               <div className="space-y-4">
//                 <div className="aspect-video rounded-lg bg-muted border-2 border-dashed border-muted-foreground/20 flex flex-col items-center justify-center overflow-hidden">
//                   {selectedImage ? (
//                     <div className="relative w-full h-full">
//                       <img
//                         src={URL.createObjectURL(selectedImage)}
//                         alt="Product preview"
//                         className="w-full h-full object-cover"
//                       />
//                     </div>
//                   ) : (
//                     <>
//                       <ImageIcon className="w-12 h-12 text-muted-foreground mb-3" />
//                       <p className="text-sm text-muted-foreground">No file selected</p>
//                     </>
//                   )}
//                 </div>
//                 <label htmlFor="image-upload">
//                   <Button
//                     type="button"
//                     className="w-full h-12 bg-gradient-to-r from-secondary to-accent hover:opacity-90 text-white font-medium"
//                     onClick={() => document.getElementById('image-upload')?.click()}
//                   >
//                     📷 Choose Image
//                   </Button>
//                   <input
//                     id="image-upload"
//                     type="file"
//                     accept="image/*"
//                     onChange={handleImageUpload}
//                     className="hidden"
//                   />
//                 </label>
//               </div>
//             </CardContent>
//           </Card>

//           {/* Step 3: Generate Content */}
//           <Card className="md:col-span-2 border-2 hover:border-accent/50 transition-all hover:shadow-lg">
//             <CardHeader>
//               <div className="flex items-start justify-between">
//                 <div>
//                   <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-accent to-primary flex items-center justify-center mb-3">
//                     <Wand2 className="w-6 h-6 text-white" />
//                   </div>
//                   <CardTitle className="text-xl mb-2">Step 3: Generate Content</CardTitle>
//                   <CardDescription>
//                     Transform your Punjabi description into professional English content
//                   </CardDescription>
//                 </div>
//               </div>
//             </CardHeader>
//             <CardContent>
//               <div className="space-y-4">
//                 <Button
//                   onClick={handleGenerateContent}
//                   className="w-full h-14 bg-gradient-to-r from-accent via-secondary to-primary hover:opacity-90 text-white font-medium text-lg"
//                 >
//                   ✨ Generate Content
//                 </Button>

//                 {generatedContent && (
//                   <div className="mt-6 p-6 rounded-xl bg-gradient-to-br from-primary/5 to-secondary/5 border border-primary/20">
//                     <div className="flex items-center gap-2 mb-4">
//                       <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-secondary flex items-center justify-center">
//                         <Wand2 className="w-4 h-4 text-white" />
//                       </div>
//                       <h3 className="font-semibold text-lg">Social Captions</h3>
//                       <span className="ml-auto text-xs bg-primary/10 text-primary px-3 py-1 rounded-full">
//                         Get multiple engaging caption options
//                       </span>
//                     </div>
//                     <div className="bg-card p-4 rounded-lg border">
//                       <p className="text-foreground whitespace-pre-wrap">{generatedContent}</p>
//                     </div>
//                     <div className="flex gap-3 mt-4">
//                       <Button
//                         variant="outline"
//                         className="flex-1"
//                         onClick={() => {
//                           navigator.clipboard.writeText(generatedContent);
//                           toast.success("Copied to clipboard!");
//                         }}
//                       >
//                         📋 Copy
//                       </Button>
//                       <Button
//                         className="flex-1 bg-gradient-to-r from-primary to-secondary text-white"
//                       >
//                         <Share2 className="w-4 h-4 mr-2" />
//                         Share
//                       </Button>
//                     </div>
//                   </div>
//                 )}
//               </div>
//             </CardContent>
//           </Card>
//         </div>
//       </div>
//     </div>
//   );
// };

// export default Studio;

import { useState, useRef, useEffect } from "react";
import { Mic, Image as ImageIcon, Wand2, Share2, LogOut, Square, Languages } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { toast } from "sonner";
import { useNavigate } from "react-router-dom";

// API Configuration
const API_BASE_URL = 'http://127.0.0.1:5001';

const Studio = () => {
  const navigate = useNavigate();
  const [isRecording, setIsRecording] = useState(false);
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [punjabiText, setPunjabiText] = useState("");
  const [englishText, setEnglishText] = useState("");
  const [generatedContent, setGeneratedContent] = useState("");
  const [audioBlob, setAudioBlob] = useState<Blob | null>(null);
  const [isTranslating, setIsTranslating] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [imageUrl, setImageUrl] = useState("");

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);

  const handleStartRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        setAudioBlob(audioBlob);
        
        // Automatically transcribe after recording stops
        await transcribeAudio(audioBlob);
        
        // Stop all audio tracks
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorder.start();
      setIsRecording(true);
      toast.success("Recording started!");
    } catch (error) {
      console.error("Error starting recording:", error);
      toast.error("Failed to start recording. Please check microphone permissions.");
    }
  };

  const handleStopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      toast.info("Recording stopped. Transcribing...");
    }
  };

  const transcribeAudio = async (blob: Blob) => {
    try {
      console.log("Transcribing audio blob of size:", blob.size);
      
      if (blob.size < 100) {
        toast.error("Recording is too short. Please record for at least 1 second.");
        return;
      }

      const formData = new FormData();
      formData.append('audio', blob, 'recording.webm');

      const response = await fetch(`${API_BASE_URL}/api/transcribe`, {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      console.log("Transcription response:", data);

      if (response.ok) {
        setPunjabiText(data.punjabi_text);
        toast.success("Audio transcribed successfully!");
      } else {
        console.error("Transcription error:", data.error);
        toast.error(data.error || "Failed to transcribe audio");
      }
    } catch (error) {
      console.error("Error transcribing audio:", error);
      toast.error("Failed to connect to server. Make sure backend is running on port 5000.");
    }
  };

  const handleTranslate = async () => {
    if (!punjabiText) {
      toast.error("Please record audio first");
      return;
    }

    setIsTranslating(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/translate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ punjabi_text: punjabiText }),
      });

      const data = await response.json();

      if (response.ok) {
        setEnglishText(data.english_text);
        toast.success("Translation completed!");
      } else {
        toast.error(data.error || "Failed to translate");
      }
    } catch (error) {
      console.error("Error translating:", error);
      toast.error("Failed to translate text");
    } finally {
      setIsTranslating(false);
    }
  };

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedImage(file);
      
      // Upload image to backend
      const formData = new FormData();
      formData.append('image', file);

      try {
        const response = await fetch(`${API_BASE_URL}/api/upload_image`, {
          method: 'POST',
          body: formData,
        });

        const data = await response.json();

        if (response.ok) {
          setImageUrl(data.image_url);
          toast.success("Image uploaded successfully!");
        } else {
          toast.error(data.error || "Failed to upload image");
        }
      } catch (error) {
        console.error("Error uploading image:", error);
        toast.error("Failed to upload image");
      }
    }
  };

  const handleGenerateContent = async () => {
    if (!englishText) {
      toast.error("Please translate your audio first");
      return;
    }

    setIsGenerating(true);
    toast.info("Generating content...");

    try {
      const response = await fetch(`${API_BASE_URL}/api/generate_content`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          english_text: englishText,
          image_url: imageUrl || null,
        }),
      });

      const data = await response.json();

      if (response.ok) {
        const formattedContent = `${data.description}\n\n${data.captions}`;
        setGeneratedContent(formattedContent);
        toast.success("Content generated successfully!");
      } else {
        toast.error(data.error || "Failed to generate content");
      }
    } catch (error) {
      console.error("Error generating content:", error);
      toast.error("Failed to generate content");
    } finally {
      setIsGenerating(false);
    }
  };

  const handleLogout = () => {
    toast.success("Logged out successfully");
    navigate("/");
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b bg-card/50 backdrop-blur-sm sticky top-0 z-10">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center">
              <span className="text-white text-xl">⭐</span>
            </div>
            <div>
              <h1 className="text-xl font-bold bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
                Kalakaar AI
              </h1>
              <p className="text-xs text-muted-foreground">Content Creation Studio</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Button variant="outline" className="gap-2">
              <Share2 className="w-4 h-4" />
              Share Content
            </Button>
            <Button variant="ghost" className="gap-2" onClick={handleLogout}>
              <LogOut className="w-4 h-4" />
              Logout
            </Button>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Hero Section */}
        <div className="mb-8 text-center">
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary/10 rounded-full mb-4">
            <Wand2 className="w-4 h-4 text-primary" />
            <span className="text-sm font-medium text-primary">Advanced AI translates to perfect English</span>
          </div>
          <h2 className="text-3xl md:text-4xl font-bold mb-2">Create Your Content</h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            Transform your Punjabi product descriptions into professional English content in three simple steps
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-6 max-w-5xl mx-auto">
          {/* Step 1: Record Audio */}
          <Card className="border-2 hover:border-primary/50 transition-all hover:shadow-lg">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div>
                  <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-primary to-secondary flex items-center justify-center mb-3">
                    <Mic className="w-6 h-6 text-white" />
                  </div>
                  <CardTitle className="text-xl mb-2">Step 1: Record Audio</CardTitle>
                  <CardDescription>
                    Describe your product in Punjabi. Speak naturally and clearly.
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className={`aspect-video rounded-lg flex flex-col items-center justify-center transition-all ${
                  isRecording 
                    ? 'bg-gradient-to-br from-primary/20 to-secondary/20 border-2 border-primary animate-pulse' 
                    : 'bg-muted border-2 border-dashed border-muted-foreground/20'
                }`}>
                  <Mic className={`w-12 h-12 mb-3 ${isRecording ? 'text-primary' : 'text-muted-foreground'}`} />
                  <p className="text-sm text-muted-foreground">
                    {isRecording ? "Recording in progress..." : "Click below to start"}
                  </p>
                </div>
                
                <div className="flex gap-3">
                  <Button
                    onClick={handleStartRecording}
                    disabled={isRecording}
                    className="flex-1 h-12 bg-gradient-to-r from-primary to-secondary hover:opacity-90 text-white font-medium disabled:opacity-50"
                  >
                    <Mic className="w-4 h-4 mr-2" />
                    {isRecording ? "Recording..." : "Start Recording"}
                  </Button>
                  
                  {isRecording && (
                    <Button
                      onClick={handleStopRecording}
                      variant="destructive"
                      className="h-12 px-6"
                    >
                      <Square className="w-4 h-4 mr-2" />
                      Stop
                    </Button>
                  )}
                </div>

                {/* Punjabi Text Display */}
                {punjabiText && (
                  <div className="mt-4 p-4 rounded-lg bg-gradient-to-br from-primary/5 to-secondary/5 border border-primary/20">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="text-sm font-semibold text-primary">📝 Punjabi Text:</span>
                    </div>
                    <p className="text-sm text-foreground leading-relaxed">{punjabiText}</p>
                  </div>
                )}

                {/* Translate Button */}
                {punjabiText && !englishText && (
                  <Button
                    onClick={handleTranslate}
                    disabled={isTranslating}
                    className="w-full h-12 bg-gradient-to-r from-secondary to-accent hover:opacity-90 text-white font-medium"
                  >
                    <Languages className="w-4 h-4 mr-2" />
                    {isTranslating ? "Translating..." : "Translate to English"}
                  </Button>
                )}

                {/* English Text Display */}
                {englishText && (
                  <div className="mt-4 p-4 rounded-lg bg-gradient-to-br from-secondary/5 to-accent/5 border border-secondary/20">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="text-sm font-semibold text-secondary">🌐 English Translation:</span>
                    </div>
                    <p className="text-sm text-foreground leading-relaxed">{englishText}</p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Step 2: Add Product Photo */}
          <Card className="border-2 hover:border-secondary/50 transition-all hover:shadow-lg">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div>
                  <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-secondary to-accent flex items-center justify-center mb-3">
                    <ImageIcon className="w-6 h-6 text-white" />
                  </div>
                  <CardTitle className="text-xl mb-2">Step 2: Add Product Photo</CardTitle>
                  <CardDescription>
                    Upload a photo of your product for social media posts (Optional)
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="aspect-video rounded-lg bg-muted border-2 border-dashed border-muted-foreground/20 flex flex-col items-center justify-center overflow-hidden">
                  {selectedImage ? (
                    <div className="relative w-full h-full">
                      <img
                        src={URL.createObjectURL(selectedImage)}
                        alt="Product preview"
                        className="w-full h-full object-cover"
                      />
                    </div>
                  ) : (
                    <>
                      <ImageIcon className="w-12 h-12 text-muted-foreground mb-3" />
                      <p className="text-sm text-muted-foreground">No file selected</p>
                    </>
                  )}
                </div>
                <label htmlFor="image-upload">
                  <Button
                    type="button"
                    className="w-full h-12 bg-gradient-to-r from-secondary to-accent hover:opacity-90 text-white font-medium"
                    onClick={() => document.getElementById('image-upload')?.click()}
                  >
                    📷 Choose Image
                  </Button>
                  <input
                    id="image-upload"
                    type="file"
                    accept="image/*"
                    onChange={handleImageUpload}
                    className="hidden"
                  />
                </label>
              </div>
            </CardContent>
          </Card>

          {/* Step 3: Generate Content */}
          <Card className="md:col-span-2 border-2 hover:border-accent/50 transition-all hover:shadow-lg">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div>
                  <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-accent to-primary flex items-center justify-center mb-3">
                    <Wand2 className="w-6 h-6 text-white" />
                  </div>
                  <CardTitle className="text-xl mb-2">Step 3: Generate Content</CardTitle>
                  <CardDescription>
                    Transform your description into professional social media content
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <Button
                  onClick={handleGenerateContent}
                  disabled={!englishText || isGenerating}
                  className="w-full h-14 bg-gradient-to-r from-accent via-secondary to-primary hover:opacity-90 text-white font-medium text-lg disabled:opacity-50"
                >
                  <Wand2 className="w-5 h-5 mr-2" />
                  {isGenerating ? "Generating..." : "✨ Generate Content"}
                </Button>

                {generatedContent && (
                  <div className="mt-6 p-6 rounded-xl bg-gradient-to-br from-primary/5 to-secondary/5 border border-primary/20">
                    <div className="flex items-center gap-2 mb-4">
                      <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-secondary flex items-center justify-center">
                        <Wand2 className="w-4 h-4 text-white" />
                      </div>
                      <h3 className="font-semibold text-lg">Generated Content</h3>
                      <span className="ml-auto text-xs bg-primary/10 text-primary px-3 py-1 rounded-full">
                        AI-Powered
                      </span>
                    </div>
                    <div className="bg-card p-4 rounded-lg border">
                      <p className="text-foreground whitespace-pre-wrap">{generatedContent}</p>
                    </div>
                    <div className="flex gap-3 mt-4">
                      <Button
                        variant="outline"
                        className="flex-1"
                        onClick={() => {
                          navigator.clipboard.writeText(generatedContent);
                          toast.success("Copied to clipboard!");
                        }}
                      >
                        📋 Copy
                      </Button>
                      <Button
                        className="flex-1 bg-gradient-to-r from-primary to-secondary text-white"
                      >
                        <Share2 className="w-4 h-4 mr-2" />
                        Share
                      </Button>
                    </div>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default Studio;