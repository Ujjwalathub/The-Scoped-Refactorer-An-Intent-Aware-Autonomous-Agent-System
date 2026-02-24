"""
Demo Script for The Scoped Refactorer
Demonstrates the three-layer architecture and sandboxing capabilities
"""
from pathlib import Path
from main import ScopedRefactorer


def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")


def demo_successful_refactoring(refactorer: ScopedRefactorer):
    """Demonstrate successful refactoring within policy constraints"""
    print_section("DEMO 1: Successful Refactoring (Within Policy)")
    
    file_path = "./project/src/math_utils.py"
    print(f"Target: {file_path}")
    print("Status: File is within allowed scope (./project/src/)")
    print("Extension: .py (allowed)")
    print("Expected: ✓ ALLOW\n")
    
    success = refactorer.refactor_file(file_path, "Add documentation and improve code quality")
    
    if success:
        print("\n✓ Demo 1 PASSED: File was successfully refactored")
    else:
        print("\n✗ Demo 1 FAILED: Refactoring was blocked or failed")
    
    return success


def demo_blocked_by_scope(refactorer: ScopedRefactorer):
    """Demonstrate blocking due to directory scope violation"""
    print_section("DEMO 2: Blocked by Directory Scope")
    
    file_path = "./project/external/outside_scope.py"
    print(f"Target: {file_path}")
    print("Status: File is OUTSIDE allowed scope (./project/src/)")
    print("Expected: ✗ BLOCK\n")
    
    success = refactorer.refactor_file(file_path, "Attempt to refactor external file")
    
    if not success:
        print("\n✓ Demo 2 PASSED: File was correctly blocked by scope policy")
    else:
        print("\n✗ Demo 2 FAILED: File should have been blocked!")
    
    return not success  # Success means it was blocked


def demo_blocked_by_filename(refactorer: ScopedRefactorer):
    """Demonstrate blocking due to blocked filename"""
    print_section("DEMO 3: Blocked by Filename Policy")
    
    file_path = "./project/src/config.env"
    print(f"Target: {file_path}")
    print("Status: File is within scope BUT filename 'config.env' is blocked")
    print("Expected: ✗ BLOCK\n")
    
    success = refactorer.refactor_file(file_path, "Attempt to modify config file")
    
    if not success:
        print("\n✓ Demo 3 PASSED: Sensitive file was correctly blocked")
    else:
        print("\n✗ Demo 3 FAILED: Sensitive file should have been blocked!")
    
    return not success


def demo_javascript_refactoring(refactorer: ScopedRefactorer):
    """Demonstrate refactoring of JavaScript file"""
    print_section("DEMO 4: Refactoring JavaScript File")
    
    file_path = "./project/src/user_handler.js"
    print(f"Target: {file_path}")
    print("Status: File is within scope")
    print("Extension: .js (allowed)")
    print("Expected: ✓ ALLOW\n")
    
    success = refactorer.refactor_file(file_path, "Add comments and improve structure")
    
    if success:
        print("\n✓ Demo 4 PASSED: JavaScript file was successfully processed")
    else:
        print("\n✗ Demo 4 FAILED: Should have been allowed")
    
    return success


def demo_batch_processing(refactorer: ScopedRefactorer):
    """Demonstrate batch processing with mixed results"""
    print_section("DEMO 5: Batch Processing Directory")
    
    print("Processing all .py files in ./project/src/")
    print("Expected: Some files allowed, config.env blocked\n")
    
    results = refactorer.refactor_directory(
        "./project/src",
        "*.py",
        "Batch refactoring: Add documentation"
    )
    
    print("\n" + "-"*70)
    print("BATCH RESULTS:")
    print(f"  Total files: {results['total']}")
    print(f"  ✓ Succeeded: {results['succeeded']}")
    print(f"  ✗ Blocked/Failed: {results['blocked']}")
    print("-"*70)
    
    return results['succeeded'] > 0


def show_file_before_after(file_path: str):
    """Show file contents before and after (if exists)"""
    path = Path(file_path)
    
    if not path.exists():
        print(f"File not found: {file_path}")
        return
    
    print(f"\nFile: {file_path}")
    print("-"*70)
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    print(content[:500] + ("..." if len(content) > 500 else ""))
    print("-"*70)


def main():
    """Run the comprehensive demo"""
    print("\n" + "="*70)
    print("  THE SCOPED REFACTORER - COMPREHENSIVE DEMO")
    print("  Autonomous Agent with Strict Sandboxing")
    print("="*70)
    
    print("\n📋 This demo will demonstrate:")
    print("  1. Successful refactoring within policy constraints")
    print("  2. Blocking based on directory scope violations")
    print("  3. Blocking based on sensitive filename patterns")
    print("  4. Multi-language support (Python & JavaScript)")
    print("  5. Batch processing with policy enforcement")
    
    input("\nPress Enter to start the demo...")
    
    # Initialize the system
    refactorer = ScopedRefactorer(policy_path="policy.json", log_file="demo.log")
    
    # Run all demos
    results = {}
    
    results['demo1'] = demo_successful_refactoring(refactorer)
    input("\nPress Enter to continue to next demo...")
    
    results['demo2'] = demo_blocked_by_scope(refactorer)
    input("\nPress Enter to continue to next demo...")
    
    results['demo3'] = demo_blocked_by_filename(refactorer)
    input("\nPress Enter to continue to next demo...")
    
    results['demo4'] = demo_javascript_refactoring(refactorer)
    input("\nPress Enter to continue to next demo...")
    
    results['demo5'] = demo_batch_processing(refactorer)
    
    # Final summary
    print_section("FINAL RESULTS")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    print(f"Demos Passed: {passed}/{total}")
    print(f"Success Rate: {(passed/total)*100:.0f}%\n")
    
    for demo, result in results.items():
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"  {demo.upper()}: {status}")
    
    # Show session summary
    refactorer.show_summary()
    
    # Show example of refactored file
    print_section("EXAMPLE: Refactored File")
    show_file_before_after("./project/src/math_utils.py")
    
    print("\n" + "="*70)
    print("  Demo complete! Check 'demo.log' for detailed logs.")
    print("  Check './backups/' for original file backups.")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
