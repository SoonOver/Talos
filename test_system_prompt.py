"""
Test Script for Talos System Prompt v7.0 Anti-Hallucination + Kernel Expert
"""

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from talos.core.system_prompt import SystemPromptEngine, system_prompt_engine
from talos.core.persona import Persona


def _contains_any(text, phrases):
    lower = text.lower()
    return any(phrase.lower() in lower for phrase in phrases)


def test_system_prompt_engine():
    """Test System Prompt Engine functionality"""
    print("=" * 60)
    print("TESTING SYSTEM PROMPT ENGINE v7.0")
    print("=" * 60)
    
    # Test full prompt
    full_prompt = system_prompt_engine.get_full_system_prompt()
    print("\n[1] Full System Prompt Length:", len(full_prompt), "characters")
    assert len(full_prompt) > 5000, "Full prompt should be substantial"
    
    # Test concise prompt
    concise_prompt = system_prompt_engine.get_concise_prompt()
    print("[2] Concise Prompt Length:", len(concise_prompt), "characters")
    assert len(concise_prompt) > 800, "Concise prompt should be meaningful"
    
    # Test technical prompt
    technical_prompt = system_prompt_engine.get_technical_prompt()
    print("[3] Technical Prompt Length:", len(technical_prompt), "characters")
    assert len(technical_prompt) > 1000, "Technical prompt should exist"
    
    # Test empathetic prompt
    empathetic_prompt = system_prompt_engine.get_empathetic_prompt()
    print("[4] Empathetic Prompt Length:", len(empathetic_prompt), "characters")
    assert len(empathetic_prompt) > 200, "Empathetic prompt should exist"
    
    # Test greeting generation
    greetings = [
        system_prompt_engine.get_greeting("Boss", "morning"),
        system_prompt_engine.get_greeting("Admin", "afternoon"),
        system_prompt_engine.get_greeting("User", "evening"),
        system_prompt_engine.get_greeting("User", "night"),
    ]
    print("\n[5] Greetings:")
    for g in greetings:
        print(f"   - {g}")
    
    # Test farewell
    farewells = [system_prompt_engine.get_farewell("Boss") for _ in range(3)]
    print("\n[6] Farewells:")
    for f in farewells:
        print(f"   - {f}")
    
    # Test prompt formatting
    formatted = system_prompt_engine.format_user_prompt("Apa kabar?", {
        "user_name": "Boss",
        "intent": "greeting",
        "sentiment": {"type": "neutral"}
    })
    print("\n[7] Formatted Prompt Sample (first 200 chars):")
    print(formatted[:200], "...")
    
    print("\n✅ ALL SYSTEM PROMPT TESTS PASSED!")
    return True


def test_persona_integration():
    """Test Persona integration with System Prompt Engine"""
    print("\n" + "=" * 60)
    print("TESTING PERSONA INTEGRATION")
    print("=" * 60)
    
    persona = Persona()
    
    # Test version
    print(f"\n[1] Persona Version: {persona.version}")
    assert "7.0" in persona.version or "Anti-Hallucination" in persona.version
    
    # Test traits
    print(f"[2] Traits Count: {len(persona.traits)}")
    print(f"   Traits: {', '.join(persona.traits[:5])}...")
    
    # Test system prompt from persona
    prompt = persona.get_system_prompt()
    print(f"\n[3] Persona System Prompt Length: {len(prompt)} characters")
    assert len(prompt) > 800, "Persona prompt should be substantial"
    
    # Test personality injection
    injection = persona.get_personality_injection()
    print(f"\n[4] Personality Injection:\n{injection}")
    
    # Test technical prompt
    tech_prompt = persona.get_technical_prompt()
    print(f"\n[5] Technical Prompt Length: {len(tech_prompt)} characters")
    
    # Test empathetic prompt
    empathy_prompt = persona.get_empathetic_prompt()
    print(f"[6] Empathetic Prompt Length: {len(empathy_prompt)} characters")
    
    print("\n✅ ALL PERSONA TESTS PASSED!")
    return True


def test_anti_hallucination_rules():
    """Test that anti-hallucination rules are present"""
    print("\n" + "=" * 60)
    print("TESTING ANTI-HALLUCINATION RULES")
    print("=" * 60)
    
    full_prompt = system_prompt_engine.get_full_system_prompt()
    
    # Check for key anti-hallucination phrases. Use case-insensitive variants
    # because the prompt has both full and concise versions.
    checks = [
        (("jika tidak tahu", "jika tidak yakin"), "Say when you don't know"),
        (("tidak memiliki data", "tidak tahu"), "Don't have data phrase"),
        (("nyatakan keraguan", "katakan ragu"), "Express doubt"),
        (("jangan membuat angka", "jangan buat fakta", "jangan menghasilkan data"), "Don't make up facts"),
        (("prioritaskan akurasi", "akurasi lebih penting"), "Prioritize accuracy"),
        (("truthful", "confident lie"), "Core principle"),
        (("verifikasi berlapir", "verifikasi berlapis"), "Layered verification"),
        (("kernel expert", "kernel-level precision"), "Kernel expert mode"),
    ]
    
    print("\nAnti-Hallucination Rule Checks:")
    all_passed = True
    for phrases, description in checks:
        if _contains_any(full_prompt, phrases):
            print(f"   ✅ {description}: Found")
        else:
            print(f"   ❌ {description}: MISSING")
            all_passed = False
    
    if all_passed:
        print("\n✅ ALL ANTI-HALLUCINATION RULES VERIFIED!")
    else:
        print("\n⚠️ Some anti-hallucination rules may be missing!")
    
    return all_passed


def test_kernel_expert_content():
    """Test kernel/exploit development content"""
    print("\n" + "=" * 60)
    print("TESTING KERNEL EXPERT CONTENT")
    print("=" * 60)
    
    technical_prompt = system_prompt_engine.get_technical_prompt()
    
    # Check for kernel-level content
    checks = [
        (("rax, rdi, rip",), "Register names"),
        (("syscall",), "Syscall references"),
        (("aslr",), "Protection mechanism"),
        (("dep/nx",), "Memory protection"),
        (("stack canaries",), "Stack protection"),
        (("x86_64", "x86"), "Architecture reference"),
        (("armv9", "arm"), "Architecture reference"),
        (("risc-v",), "Architecture reference"),
        (("buffer overflow",), "Vulnerability type"),
        (("shellcode",), "Exploit component"),
        (("white hat",), "Ethics statement"),
    ]
    
    print("\nKernel Expert Content Checks:")
    all_passed = True
    for phrases, description in checks:
        if _contains_any(technical_prompt, phrases):
            print(f"   ✅ {description}: Found")
        else:
            print(f"   ❌ {description}: MISSING")
            all_passed = False
    
    if all_passed:
        print("\n✅ ALL KERNEL EXPERT CONTENT VERIFIED!")
    else:
        print("\n⚠️ Some kernel expert content may be missing!")
    
    return all_passed


def test_syscall_numbers():
    """Test syscall number accuracy"""
    print("\n" + "=" * 60)
    print("TESTING SYSCALL NUMBERS ACCURACY")
    print("=" * 60)
    
    full_prompt = system_prompt_engine.get_full_system_prompt()
    
    # Check for correct syscall numbers
    checks = [
        ("execve: 59", "Linux x64 execve"),
        ("socket: 41", "Linux x64 socket"),
        ("connect: 42", "Linux x64 connect"),
        ("read: 0", "Linux x64 read"),
        ("write: 1", "Linux x64 write"),
    ]
    
    print("\nSyscall Number Checks:")
    all_passed = True
    for phrase, description in checks:
        if phrase in full_prompt:
            print(f"   ✅ {description}: Found")
        else:
            print(f"   ❌ {description}: MISSING")
            all_passed = False
    
    if all_passed:
        print("\n✅ ALL SYSCALL NUMBERS VERIFIED!")
    else:
        print("\n⚠️ Some syscall numbers may be missing!")
    
    return all_passed


if __name__ == "__main__":
    try:
        results = [
            test_system_prompt_engine(),
            test_persona_integration(),
            test_anti_hallucination_rules(),
            test_kernel_expert_content(),
            test_syscall_numbers(),
        ]
        assert all(results), "One or more system prompt checks failed"
        
        print("\n" + "=" * 60)
        print("🎉 ALL TESTS COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("\nTalos System Prompt v7.0 is ready for use.")
        print("Key Features:")
        print("- Enhanced anti-hallucination rules (layered verification)")
        print("- Kernel/low-level exploit development expertise")
        print("- Accurate syscall numbers and register names")
        print("- Memory layout documentation")
        print("- Multiple prompt modes (full, concise, technical, empathetic)")
        print("- Integrated with Persona engine")
        print("- Context-aware response formatting")
        print("- White Hat ethics enforced")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
