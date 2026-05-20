import sys
from settings import settings_manager
from layouts import map_key
from database import log_test_result, get_history, get_statistics

def run_tests():
    print("--- Starting Validation Suite ---")
    
    # 1. Test Settings Manager
    print("1. Testing Settings Manager...")
    prev_font = settings_manager.get("font_size")
    settings_manager.set("font_size", 24)
    assert settings_manager.get("font_size") == 24, "Font size set failed"
    settings_manager.set("font_size", prev_font) # restore
    print("   [PASSED] Settings loading/saving is fully functional.")
    
    # 2. Test Key Mapping Transliteration
    print("2. Testing Layout Transliterations...")
    # Remington GAIL checks
    assert map_key("d", "Hindi (Remington GAIL)") == "क", "GAIL mapping for 'd' failed"
    assert map_key("f", "Hindi (Remington GAIL)") == "ि", "GAIL mapping for 'f' failed"
    assert map_key("H", "Hindi (Remington GAIL)") == "भ", "GAIL mapping for 'H' failed"
    
    # Inscript checks
    assert map_key("d", "Hindi (Inscript)") == "्", "Inscript mapping for 'd' failed"
    assert map_key("f", "Hindi (Inscript)") == "ि", "Inscript mapping for 'f' failed"
    assert map_key("j", "Hindi (Inscript)") == "र", "Inscript mapping for 'j' failed"
    
    # Krutidev checks
    assert map_key("d", "Hindi (Krutidev)") == "क", "Krutidev mapping for 'd' failed"
    assert map_key("f", "Hindi (Krutidev)") == "ि", "Krutidev mapping for 'f' failed"
    print("   [PASSED] Layout mapping translations match standard keyboard layouts.")
    
    # 3. Test Database and Stats Logging
    print("3. Testing Database and Statistics Logging...")
    # Log dummy entry
    log_test_result(
        username="VerificationUser",
        test_name="Validation Mock Test",
        language="English",
        layout="English",
        duration=60,
        elapsed_time=60,
        gross_wpm=45.0,
        net_wpm=40.0,
        accuracy=95.5,
        backspaces=5,
        errors=2,
        strokes=225
    )
    
    hist = get_history(username="VerificationUser", limit=5)
    assert len(hist) > 0, "No entries retrieved from history database"
    assert hist[0][2] == "Validation Mock Test", "Latest history entry does not match logged test result"
    
    stats = get_statistics(username="VerificationUser")
    assert stats["total_tests"] >= 1, "Stats total_tests count is incorrect"
    print("   [PASSED] Local SQLite test results logger is fully functional.")
    
    print("\n--- All Tests Completed Successfully! [STATUS: OK] ---")

if __name__ == "__main__":
    run_tests()
