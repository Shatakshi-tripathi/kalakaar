import { useState } from "react";
import { Mic, Image as ImageIcon, Wand2, Share2, LogOut } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { toast } from "sonner";
import { useNavigate } from "react-router-dom";

const Studio = () => {
  const navigate = useNavigate();
  const [isRecording, setIsRecording] = useState(false);
  const [selectedImage, setSelectedImage] = useState<File | null>(null);
  const [generatedContent, setGeneratedContent] = useState("");

  const handleStartRecording = () => {
    setIsRecording(true);
    toast.success("Recording started!");
    // Simulate recording stop after 3 seconds
    setTimeout(() => {
      setIsRecording(false);
      toast.info("Recording stopped");
    }, 3000);
  };

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedImage(file);
      toast.success("Image uploaded successfully!");
    }
  };

  const handleGenerateContent = () => {
    toast.info("Generating content...");
    setTimeout(() => {
      setGeneratedContent(
        "🌟 Discover the artistry of handcrafted jewelry! Each piece tells a unique story, blending traditional Punjabi craftsmanship with modern elegance. Perfect for special occasions or everyday wear. ✨\n\n#HandmadeJewelry #ArtisanCraft #PunjabiCrafts"
      );
      toast.success("Content generated!");
    }, 2000);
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
                <Button
                  onClick={handleStartRecording}
                  disabled={isRecording}
                  className="w-full h-12 bg-gradient-to-r from-primary to-secondary hover:opacity-90 text-white font-medium"
                >
                  {isRecording ? "Recording..." : "🎤 Start Recording"}
                </Button>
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
                    Transform your Punjabi description into professional English content
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <Button
                  onClick={handleGenerateContent}
                  className="w-full h-14 bg-gradient-to-r from-accent via-secondary to-primary hover:opacity-90 text-white font-medium text-lg"
                >
                  ✨ Generate Content
                </Button>

                {generatedContent && (
                  <div className="mt-6 p-6 rounded-xl bg-gradient-to-br from-primary/5 to-secondary/5 border border-primary/20">
                    <div className="flex items-center gap-2 mb-4">
                      <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-secondary flex items-center justify-center">
                        <Wand2 className="w-4 h-4 text-white" />
                      </div>
                      <h3 className="font-semibold text-lg">Social Captions</h3>
                      <span className="ml-auto text-xs bg-primary/10 text-primary px-3 py-1 rounded-full">
                        Get multiple engaging caption options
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
