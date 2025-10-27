// frontend/src/pages/Index.tsx
import { Link } from "react-router-dom";
import { Star, Sparkles, Globe } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useLanguage } from "@/contexts/LanguageContext";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

const Index = () => {
  const { language, setLanguage, t } = useLanguage();

  return (
    <div className="min-h-screen bg-background">
      {/* Navigation */}
      <nav className="absolute top-0 left-0 right-0 z-10 p-6">
        <div className="container mx-auto flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center">
              <Star className="w-4 h-4 text-white fill-white" />
            </div>
            <span className="font-bold text-lg">Kalakaar AI</span>
          </div>
          <div className="flex items-center gap-3">
            {/* Language Selector */}
            <Select value={language} onValueChange={(value: any) => setLanguage(value)}>
              <SelectTrigger className="w-[140px] bg-white/80 backdrop-blur-sm">
                <Globe className="w-4 h-4 mr-2" />
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="en">English</SelectItem>
                <SelectItem value="pa">ਪੰਜਾਬੀ</SelectItem>
                <SelectItem value="hi">हिंदी</SelectItem>
              </SelectContent>
            </Select>
            <Link to="/signin">
              <Button variant="outline" className="bg-white/80 backdrop-blur-sm">
                {t('nav.signIn')}
              </Button>
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="min-h-screen flex items-center justify-center px-4 py-20">
        <div className="container mx-auto max-w-5xl text-center">
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary/10 rounded-full mb-8 animate-fade-in">
            <Star className="w-4 h-4 text-primary" />
            <span className="text-sm font-medium text-primary">{t('landing.tagline')}</span>
          </div>

          <h1 className="text-5xl md:text-7xl font-bold mb-6 leading-tight">
            {t('landing.title1')}{" "}
            <span className="bg-gradient-to-r from-primary via-secondary to-accent bg-clip-text text-transparent">
              {t('landing.title2')}
            </span>
            <br />
            {t('landing.title3')}{" "}
            <span className="bg-gradient-to-r from-accent via-secondary to-primary bg-clip-text text-transparent">
              {t('landing.title4')}
            </span>
          </h1>

          <p className="text-xl text-muted-foreground mb-12 max-w-3xl mx-auto leading-relaxed">
            {t('landing.description')}
          </p>

          <div className="flex flex-wrap items-center justify-center gap-4 mb-16">
            <Link to="/signup">
              <Button
                size="lg"
                className="h-14 px-8 bg-gradient-to-r from-primary to-secondary hover:opacity-90 text-white font-medium text-lg gap-2"
              >
                <Sparkles className="w-5 h-5" />
                {t('landing.startCreating')}
              </Button>
            </Link>
            <Link to="/signin">
              <Button
                size="lg"
                variant="outline"
                className="h-14 px-8 text-lg"
              >
                🔑 {t('nav.signIn')}
              </Button>
            </Link>
          </div>

          {/* Feature Pills */}
          <div className="flex flex-wrap items-center justify-center gap-6 text-sm">
            <div className="flex items-center gap-2 px-4 py-2 rounded-full bg-card border">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center">
                <span className="text-white font-bold text-xs">NEW</span>
              </div>
              <span className="font-medium">
                {language === 'pa' ? 'ਨਵਾਂ ਪਲੇਟਫਾਰਮ' : 'Platform'}
              </span>
            </div>
            <div className="flex items-center gap-2 px-4 py-2 rounded-full bg-card border">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-secondary to-accent flex items-center justify-center">
                <span className="text-white font-bold text-xs">FREE</span>
              </div>
              <span className="font-medium">
                {language === 'pa' ? 'ਮੁਫਤ ਸ਼ੁਰੂਆਤ' : 'To Start'}
              </span>
            </div>
            <div className="flex items-center gap-2 px-4 py-2 rounded-full bg-card border">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-accent to-primary flex items-center justify-center">
                <span className="text-white font-bold text-xs">AI</span>
              </div>
              <span className="font-medium">
                {language === 'pa' ? 'ਸੰਚਾਲਿਤ' : 'Powered'}
              </span>
            </div>
          </div>

          {/* Floating Action Buttons - Right Side */}
          <div className="fixed right-6 top-1/2 -translate-y-1/2 space-y-4 hidden lg:flex flex-col">
            <Link to="/dashboard">
              <button className="w-14 h-14 rounded-full bg-gradient-to-br from-primary to-secondary text-white flex items-center justify-center shadow-lg hover:scale-110 transition-transform">
                ℹ️
              </button>
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Index;