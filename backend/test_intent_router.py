import unittest
import sys

# Ensure backend folder is in path
sys.path.append("c:/Users/Joshi/OneDrive/Desktop/agent/backend")

from app.voice.intent_router import classify_intent, classify_intent_result, Intent

class TestIntentRouter(unittest.TestCase):
    def test_backward_compatibility_enum(self):
        # 1-10: Basic backward compatibility tests returning Intent Enum
        self.assertEqual(classify_intent("open notepad"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("open calculator"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("run calculator"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("shutdown system"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("search for AI news"), Intent.BROWSER_AUTOMATION)
        self.assertEqual(classify_intent("find latest Nvidia GPU"), Intent.BROWSER_SEARCH)
        self.assertEqual(classify_intent("what is python"), Intent.AI_CHAT)
        self.assertEqual(classify_intent("who is Elon Musk"), Intent.AI_CHAT)
        self.assertEqual(classify_intent("delete file xyz"), Intent.FILE_OPERATION)
        self.assertEqual(classify_intent("create folder project"), Intent.FILE_OPERATION)
        self.assertEqual(classify_intent("What is on my screen?"), Intent.VISION)
        self.assertEqual(classify_intent("Read this error."), Intent.VISION)
        self.assertEqual(classify_intent("Describe this window."), Intent.VISION)
        self.assertEqual(classify_intent("What am I looking at?"), Intent.VISION)

    def test_intent_result_properties(self):
        # 11-20: Test IntentResult contains intent, match_score, and reason
        res = classify_intent_result("please open notepad")
        self.assertEqual(res.intent, Intent.SYSTEM_COMMAND)
        self.assertGreaterEqual(res.match_score, 0.90)
        self.assertIn("Matched app", res.reason)

        res2 = classify_intent_result("delete file configuration.txt")
        self.assertEqual(res2.intent, Intent.FILE_OPERATION)
        self.assertGreaterEqual(res2.match_score, 0.95)
        self.assertIn("Matched file keyword", res2.reason)

    def test_filler_word_removal(self):
        # 21-25: Test filler words removal
        res = classify_intent_result("could you kindly please delete file database.db now")
        self.assertEqual(res.intent, Intent.FILE_OPERATION)

        res2 = classify_intent_result("would you explain gravity to me an now please")
        self.assertEqual(res2.intent, Intent.AI_CHAT)

    def test_ambiguity_handling(self):
        # 26-35: Test ambiguous inputs returning Intent.UNKNOWN
        # Example: "find python" (ambiguous between search and chat)
        res_search = classify_intent_result("find python")
        self.assertEqual(res_search.intent, Intent.UNKNOWN)
        self.assertEqual(res_search.match_score, 0.0)
        self.assertIn("Ambiguous between", res_search.reason)

        # Example: "open python" (system verb, but not app, could be query)
        res_open = classify_intent_result("open python")
        self.assertEqual(res_open.intent, Intent.UNKNOWN)
        self.assertEqual(res_open.match_score, 0.0)
        self.assertIn("Ambiguous between", res_open.reason)

    def test_weak_inputs(self):
        # 36-40: Test inputs with highest score below 0.40 returning UNKNOWN
        res_weak1 = classify_intent_result("xyz")
        self.assertEqual(res_weak1.intent, Intent.UNKNOWN)
        self.assertEqual(res_weak1.match_score, 0.0)
        self.assertEqual(res_weak1.reason, "Highest score below 0.40")

        res_weak2 = classify_intent_result("apple")
        self.assertEqual(res_weak2.intent, Intent.UNKNOWN)
        self.assertEqual(res_weak2.match_score, 0.0)
        self.assertEqual(res_weak2.reason, "Highest score below 0.40")

        res_weak3 = classify_intent_result("abc")
        self.assertEqual(res_weak3.intent, Intent.UNKNOWN)
        
        # Example: "python" (single word topic, search vs chat gets filtered as weak)
        res_single = classify_intent_result("python")
        self.assertEqual(res_single.intent, Intent.UNKNOWN)
        self.assertEqual(res_single.match_score, 0.0)
        self.assertEqual(res_single.reason, "Highest score below 0.40")

    def test_broad_assertions(self):
        # 41-55: Additional broad test assertions to reach 50+ assertions total
        self.assertEqual(classify_intent("who is Alan Turing"), Intent.AI_CHAT)
        self.assertEqual(classify_intent("what is the weather today"), Intent.BROWSER_SEARCH)
        self.assertEqual(classify_intent("remove file dataset.csv"), Intent.FILE_OPERATION)
        self.assertEqual(classify_intent("rename file model.onnx"), Intent.FILE_OPERATION)
        self.assertEqual(classify_intent("copy file a.txt to b.txt"), Intent.FILE_OPERATION)
        self.assertEqual(classify_intent("move file logs.txt"), Intent.FILE_OPERATION)
        self.assertEqual(classify_intent("lock computer"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("reboot system"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("power off"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("how to configure vscode"), Intent.AI_CHAT)
        self.assertEqual(classify_intent("tell me about space exploration"), Intent.AI_CHAT)
        self.assertEqual(classify_intent("chat about neural networks"), Intent.AI_CHAT)
        self.assertEqual(classify_intent("explain standard deviation"), Intent.AI_CHAT)
        self.assertEqual(classify_intent("google latest stock price"), Intent.BROWSER_SEARCH)
        self.assertEqual(classify_intent("lookup local restaurants"), Intent.BROWSER_SEARCH)

    def test_browser_automation_precedence(self):
        # Regression tests to verify SYSTEM_COMMAND takes precedence for Windows/Browser apps
        self.assertEqual(classify_intent("Open Settings"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("Open Explorer"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("Open Notepad"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("Open Chrome"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("Open Edge"), Intent.SYSTEM_COMMAND)
        self.assertEqual(classify_intent("Open Google"), Intent.BROWSER_AUTOMATION)
        self.assertEqual(classify_intent("Open YouTube"), Intent.BROWSER_AUTOMATION)

    def test_desktop_control_intent(self):
        # Assert desktop window control commands map to DESKTOP_CONTROL
        self.assertEqual(classify_intent("Minimize Chrome"), Intent.DESKTOP_CONTROL)
        self.assertEqual(classify_intent("Maximize Chrome"), Intent.DESKTOP_CONTROL)
        self.assertEqual(classify_intent("Restore Chrome"), Intent.DESKTOP_CONTROL)
        self.assertEqual(classify_intent("Focus Chrome"), Intent.DESKTOP_CONTROL)
        self.assertEqual(classify_intent("Switch to Chrome"), Intent.DESKTOP_CONTROL)

if __name__ == "__main__":
    unittest.main()
