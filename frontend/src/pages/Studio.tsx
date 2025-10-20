// src/pages/Studio.tsx
import React, { useState, useRef, useCallback, useEffect } from 'react';
import { Link } from "react-router-dom";
import { 
  Mic, 
  StopCircle, 
  Volume2, 
  Loader2, 
  Upload, 
  Sparkles,
  Star,
  ArrowLeft,
  CheckCircle,
  Image as ImageIcon
} from "lucide-react";
import { Button } from '@/components/ui/button'; 
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from '@/components/ui/progress';
import { useMicrophoneRecorder } from '@/hooks/useMicrophoneRecorder';

const API_BASE_URL = 'http://127.0.0.1:5001/api';

interface CollectedInfo {
    [key: string]: { punjabi: string, english: string };
}

interface GeneratedContent {
  description: string;
  captions: string;
  model_used?: string;
}

const Studio: React.FC = () => {
    // --- Auth State ---
    const [isAuthenticated, setIsAuthenticated] = useState<boolean>(false);
    const [isCheckingAuth, setIsCheckingAuth] = useState<boolean>(true);
    const [authError, setAuthError] = useState<string>('');
    
    // --- Conversation State ---
    const [sessionId, setSessionId] = useState<string | null>(null);
    const [aiQuestion, setAiQuestion] = useState<string>('');
    const [aiQuestionEn, setAiQuestionEn] = useState<string>('Click "Start Conversation" to begin.');
    const [isSpeaking, setIsSpeaking] = useState(false);
    const [isTranscribing, setIsTranscribing] = useState(false);
    const [progress, setProgress] = useState(0);
    const [isComplete, setIsComplete] = useState(false);
    const [collectedInfo, setCollectedInfo] = useState<CollectedInfo | null>(null);
    const [error, setError] = useState<string>('');
    
    // --- Image State ---
    const [imageFile, setImageFile] = useState<File | null>(null);
    const [imageUrl, setImageUrl] = useState<string | null>(null);
    const [isUploading, setIsUploading] = useState(false);

    // --- Generated Content State ---
    const [generatedContent, setGeneratedContent] = useState<GeneratedContent | null>(null);
    const [isGenerating, setIsGenerating] = useState(false);

    // --- Audio Playback Ref ---
    const audioRef = useRef<HTMLAudioElement | null>(null);
    
    // Initialize audio element once on mount
    useEffect(() => {
        if (!audioRef.current) {
            audioRef.current = new Audio();
        }
    }, []); 

    // --- Core Playback Logic ---
    const playAudio = useCallback((relativeUrl: string | null) => {
        if (!relativeUrl || !audioRef.current) {
            setIsSpeaking(false);
            return;
        }

        const fullUrl = `http://127.0.0.1:5001${relativeUrl}`; 
        
        const handleEnd = () => {
             setIsSpeaking(false);
        };
        
        const handleError = (e: Event | string) => {
            console.error("Audio Playback Error:", e);
            setError("Error playing AI audio.");
            setIsSpeaking(false);
        };

        if (audioRef.current) {
             audioRef.current.src = fullUrl;
             
             // Clean up previous listeners
             audioRef.current.removeEventListener('ended', handleEnd);
             audioRef.current.removeEventListener('error', handleError);
             
             // Set new listeners
             audioRef.current.addEventListener('ended', handleEnd);
             audioRef.current.addEventListener('error', handleError);

             setIsSpeaking(true);

             audioRef.current.play().catch(e => {
                 console.warn("Autoplay blocked:", e);
                 setIsSpeaking(false);
             });
        }
    }, []);

    // --- Mic Recorder Setup ---
    const handleRecordedAudio = useCallback((audioBlob: Blob) => {
        sendUserAudio(audioBlob);
    }, [sessionId]);

    const { isRecording, startRecording, stopRecording, error: micError } = useMicrophoneRecorder(handleRecordedAudio);

    // Display mic error
    useEffect(() => {
        if (micError) setError(micError);
    }, [micError]);

    // --- Conversation Handlers ---
    const startConversation = async () => {
        try {
            setError('');
            const response = await fetch(`${API_BASE_URL}/conversation/start`, {
                method: 'POST',
                credentials: 'include' 
            });
            
            if (!response.ok) {
                if (response.status === 401) {
                    throw new Error("Please log in to continue.");
                }
                throw new Error(`Start failed: ${response.statusText}`);
            }
            
            const data = await response.json();

            setSessionId(data.session_id);
            setAiQuestion(data.question);
            setAiQuestionEn(data.question_en);
            setProgress(data.progress);
            
            playAudio(data.audio_url);

        } catch (err) {
            console.error("Start Conversation Error:", err);
            setError(err instanceof Error ? err.message : "Could not start conversation");
        }
    };

    const sendUserAudio = async (audioBlob: Blob) => {
        if (!sessionId) return;
        
        setIsTranscribing(true);
        setError('');

        try {
            const formData = new FormData();
            formData.append('session_id', sessionId);
            formData.append('audio', audioBlob, 'user_response.webm'); 
            
            const response = await fetch(`${API_BASE_URL}/conversation/respond`, {
                method: 'POST',
                credentials: 'include',
                body: formData
            });
            
            if (!response.ok) throw new Error(`Response failed: ${response.statusText}`);
            
            const data = await response.json();

            setIsTranscribing(false);
            
            if (data.collected_info) {
                setCollectedInfo(data.collected_info);
            }
            
            setProgress(data.progress);

            if (data.completed) {
                setIsComplete(true);
                setAiQuestion(data.message || "Conversation completed!");
                setAiQuestionEn("Upload an image to generate your content");
            } else {
                setAiQuestion(data.next_question);
                setAiQuestionEn(data.next_question_en);
                playAudio(data.audio_url);
            }

        } catch (err) {
            console.error("Respond Error:", err);
            setError(err instanceof Error ? err.message : "Failed to process response");
            setIsTranscribing(false);
        }
    };
    
    // --- Image Handling ---
    const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            setImageFile(e.target.files[0]);
        }
    };

    const uploadImageAndGenerate = async () => {
        if (!imageFile || !sessionId) return;
        
        try {
            setIsUploading(true);
            setError('');

            // Upload image first
            const formData = new FormData();
            formData.append('image', imageFile);

            const uploadResponse = await fetch(`${API_BASE_URL}/upload_image`, {
                method: 'POST',
                credentials: 'include',
                body: formData
            });
            
            if (!uploadResponse.ok) throw new Error('Image upload failed');
            
            const uploadData = await uploadResponse.json();
            setImageUrl(uploadData.image_url);
            setIsUploading(false);

            // Generate content
            setIsGenerating(true);
            const generateResponse = await fetch(`${API_BASE_URL}/conversation/generate`, {
                method: 'POST',
                credentials: 'include',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    session_id: sessionId,
                    image_url: uploadData.image_url 
                })
            });

            if (!generateResponse.ok) throw new Error('Content generation failed');
            
            const contentData = await generateResponse.json();
            setGeneratedContent(contentData);
            setIsGenerating(false);

        } catch (err) {
            console.error("Upload/Generate Error:", err);
            setError(err instanceof Error ? err.message : "Failed to upload or generate");
            setIsUploading(false);
            setIsGenerating(false);
        }
    };

    const resetConversation = () => {
        setSessionId(null);
        setAiQuestion('');
        setAiQuestionEn('Click "Start Conversation" to begin.');
        setProgress(0);
        setIsComplete(false);
        setCollectedInfo(null);
        setImageFile(null);
        setImageUrl(null);
        setGeneratedContent(null);
        setError('');
    };

    return (
        <div className="min-h-screen bg-background">
            {/* Header */}
            <header className="border-b bg-card/50 backdrop-blur-sm sticky top-0 z-10">
                <div className="container mx-auto px-4 py-4 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <Link to="/" className="flex items-center gap-3">
                            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center">
                                <Star className="w-6 h-6 text-white fill-white" />
                            </div>
                            <div>
                                <h1 className="text-xl font-bold bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
                                    Kalakaar AI
                                </h1>
                                <p className="text-xs text-muted-foreground">Content Studio</p>
                            </div>
                        </Link>
                    </div>
                    <Link to="/">
                        <Button variant="outline">
                            <ArrowLeft className="w-4 h-4 mr-2" />
                            Back to Home
                        </Button>
                    </Link>
                </div>
            </header>

            <div className="container mx-auto px-4 py-12">
                {/* Hero */}
                <div className="text-center mb-8">
                    <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary/10 rounded-full mb-4">
                        <Sparkles className="w-4 h-4 text-primary" />
                        <span className="text-sm font-medium text-primary">AI-Powered Studio</span>
                    </div>
                    <h1 className="text-3xl md:text-4xl font-bold mb-2">
                        <span className="bg-gradient-to-r from-primary via-secondary to-accent bg-clip-text text-transparent">
                            Create Your Content
                        </span>
                    </h1>
                    <p className="text-muted-foreground">
                        {aiQuestionEn}
                    </p>
                </div>

                {/* Error Alert */}
                {error && (
                    <Card className="mb-6 border-destructive">
                        <CardContent className="pt-6">
                            <p className="text-destructive text-center">{error}</p>
                        </CardContent>
                    </Card>
                )}

                {/* Progress Bar */}
                {sessionId && !isComplete && (
                    <Card className="mb-6">
                        <CardContent className="pt-6">
                            <div className="flex items-center justify-between mb-2">
                                <span className="text-sm font-medium">Conversation Progress</span>
                                <span className="text-sm font-bold bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
                                    {progress}%
                                </span>
                            </div>
                            <Progress value={progress} className="h-2" />
                        </CardContent>
                    </Card>
                )}

                {/* Main Grid */}
                <div className="grid md:grid-cols-3 gap-6 mb-6">
                    
                    {/* Step 1: Record Audio */}
                    <Card className="border-2 hover:border-primary/50 transition-all">
                        <CardHeader>
                            <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-primary to-secondary flex items-center justify-center mb-4">
                                <Mic className="w-6 h-6 text-white" />
                            </div>
                            <CardTitle>Step 1: AI Conversation</CardTitle>
                            <CardDescription>
                                {aiQuestion || 'Ready to start your conversation'}
                            </CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-4">
                            {/* Status Indicators */}
                            <div className="text-center py-4">
                                {isSpeaking && (
                                    <div className="flex items-center justify-center gap-2 text-primary">
                                        <Volume2 className="w-5 h-5 animate-pulse" />
                                        <span className="font-medium">AI Speaking...</span>
                                    </div>
                                )}
                                {isTranscribing && (
                                    <div className="flex items-center justify-center gap-2 text-secondary">
                                        <Loader2 className="w-5 h-5 animate-spin" />
                                        <span className="font-medium">Processing...</span>
                                    </div>
                                )}
                                {isRecording && (
                                    <div className="flex items-center justify-center gap-2 text-destructive">
                                        <div className="w-3 h-3 rounded-full bg-destructive animate-pulse" />
                                        <span className="font-medium">Recording...</span>
                                    </div>
                                )}
                            </div>

                            {/* Recording Button */}
                            {!sessionId ? (
                                <Button 
                                    className="w-full bg-gradient-to-r from-primary to-secondary text-white"
                                    onClick={startConversation}
                                >
                                    <Sparkles className="w-4 h-4 mr-2" />
                                    Start Conversation
                                </Button>
                            ) : isRecording ? (
                                <Button 
                                    className="w-full bg-destructive text-white"
                                    onClick={stopRecording}
                                >
                                    <StopCircle className="w-4 h-4 mr-2" />
                                    Stop Recording
                                </Button>
                            ) : (
                                <Button 
                                    className="w-full bg-gradient-to-r from-primary to-secondary text-white"
                                    onClick={startRecording}
                                    disabled={isSpeaking || isTranscribing || isComplete}
                                >
                                    <Mic className="w-4 h-4 mr-2" />
                                    {isSpeaking ? 'AI Speaking...' : 'Start Talking'}
                                </Button>
                            )}

                            {/* Replay Audio */}
                            {sessionId && audioRef.current?.src && (
                                <Button 
                                    variant="outline"
                                    size="sm"
                                    className="w-full"
                                    onClick={() => audioRef.current?.play()}
                                >
                                    <Volume2 className="w-4 h-4 mr-2" />
                                    Replay Question
                                </Button>
                            )}
                        </CardContent>
                    </Card>

                    {/* Step 2: Add Product Photo */}
                    <Card className="border-2 hover:border-secondary/50 transition-all">
                        <CardHeader>
                            <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-secondary to-accent flex items-center justify-center mb-4">
                                <ImageIcon className="w-6 h-6 text-white" />
                            </div>
                            <CardTitle>Step 2: Product Photo</CardTitle>
                            <CardDescription>
                                Upload your product image (optional but recommended)
                            </CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-4">
                            <Input 
                                type="file" 
                                accept="image/*" 
                                onChange={handleImageChange}
                                disabled={!isComplete || isUploading}
                            />
                            
                            {imageFile && !imageUrl && (
                                <p className="text-sm text-muted-foreground">
                                    Selected: {imageFile.name}
                                </p>
                            )}

                            {imageUrl && (
                                <div className="text-center">
                                    <CheckCircle className="w-8 h-8 text-green-500 mx-auto mb-2" />
                                    <p className="text-sm text-green-600">Image uploaded!</p>
                                </div>
                            )}
                        </CardContent>
                    </Card>
                    
                    {/* Step 3: Generate Content */}
                    <Card className="border-2 hover:border-accent/50 transition-all">
                        <CardHeader>
                            <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-accent to-primary flex items-center justify-center mb-4">
                                <Sparkles className="w-6 h-6 text-white" />
                            </div>
                            <CardTitle>Step 3: Generate</CardTitle>
                            <CardDescription>
                                Create professional content from your conversation
                            </CardDescription>
                        </CardHeader>
                        <CardContent>
                            <Button 
                                className="w-full bg-gradient-to-r from-accent to-primary text-white"
                                onClick={uploadImageAndGenerate}
                                disabled={!isComplete || !imageFile || isUploading || isGenerating}
                            >
                                {isUploading || isGenerating ? (
                                    <>
                                        <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                                        {isUploading ? 'Uploading...' : 'Generating...'}
                                    </>
                                ) : (
                                    <>
                                        <Sparkles className="w-4 h-4 mr-2" />
                                        Generate Content
                                    </>
                                )}
                            </Button>
                        </CardContent>
                    </Card>
                </div>

                {/* Generated Content Display */}
                {generatedContent && (
                    <Card className="border-2">
                        <CardHeader>
                            <CardTitle className="flex items-center gap-2 text-2xl">
                                <Sparkles className="w-6 h-6 text-primary" />
                                <span className="bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent">
                                    Your Generated Content
                                </span>
                            </CardTitle>
                        </CardHeader>
                        <CardContent className="space-y-6">
                            {imageUrl && (
                                <div className="rounded-lg overflow-hidden border-2 border-primary/20">
                                    <img src={imageUrl} alt="Product" className="w-full h-auto max-h-96 object-cover" />
                                </div>
                            )}

                            <div>
                                <h4 className="font-semibold text-lg mb-3 flex items-center gap-2">
                                    <ImageIcon className="w-5 h-5 text-secondary" />
                                    Product Description
                                </h4>
                                <div className="bg-gradient-to-br from-primary/5 to-secondary/5 p-4 rounded-lg border border-primary/10">
                                    <p className="text-foreground leading-relaxed">
                                        {generatedContent.description}
                                    </p>
                                </div>
                            </div>

                            <div>
                                <h4 className="font-semibold text-lg mb-3 flex items-center gap-2">
                                    <Sparkles className="w-5 h-5 text-accent" />
                                    Social Media Captions
                                </h4>
                                <div className="bg-gradient-to-br from-secondary/5 to-accent/5 p-4 rounded-lg border border-secondary/10 whitespace-pre-line">
                                    <p className="text-foreground leading-relaxed">
                                        {generatedContent.captions}
                                    </p>
                                </div>
                            </div>

                            <Button
                                onClick={resetConversation}
                                size="lg"
                                className="w-full h-12 bg-gradient-to-r from-primary to-secondary text-white"
                            >
                                <Sparkles className="w-5 h-5 mr-2" />
                                Create Another Product
                            </Button>
                        </CardContent>
                    </Card>
                )}

                {/* Debug Info (Remove in production) */}
                {process.env.NODE_ENV === 'development' && (
                    <details className="mt-6">
                        <summary className="cursor-pointer text-sm text-muted-foreground hover:text-foreground">
                            Debug Info
                        </summary>
                        <pre className="mt-2 p-4 bg-muted rounded-lg text-xs overflow-auto">
                            {JSON.stringify({sessionId, progress, isComplete, collectedInfo, imageUrl}, null, 2)}
                        </pre>
                    </details>
                )}
            </div>
        </div>
    );
};

export default Studio;