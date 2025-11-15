# Environment Variables Setup

NutriMCP requires two environment variables to connect to Supabase:
- `SUPABASE_URL` - Your Supabase project URL
- `SUPABASE_KEY` - Your Supabase anon/public key

## Setup Options

You can configure these in two ways. The application checks **system environment variables first**, then falls back to `.env` file.

---

## Option 1: System Environment Variables (Recommended)

### Windows

#### Temporary (Current Session Only)
```cmd
# Command Prompt
set SUPABASE_URL=https://your-project.supabase.co
set SUPABASE_KEY=your-anon-key-here

# PowerShell
$env:SUPABASE_URL="https://your-project.supabase.co"
$env:SUPABASE_KEY="your-anon-key-here"
```

#### Permanent (All Sessions)

**Via GUI:**
1. Press `Win + X` and select **System**
2. Click **Advanced system settings**
3. Click **Environment Variables**
4. Under **User variables**, click **New**
5. Add:
   - Variable name: `SUPABASE_URL`
   - Variable value: `https://your-project.supabase.co`
6. Click **OK**
7. Repeat for `SUPABASE_KEY`
8. Click **OK** to close all dialogs
9. **Restart your terminal** for changes to take effect

**Via PowerShell (Admin):**
```powershell
[System.Environment]::SetEnvironmentVariable('SUPABASE_URL', 'https://your-project.supabase.co', 'User')
[System.Environment]::SetEnvironmentVariable('SUPABASE_KEY', 'your-anon-key-here', 'User')
```

### macOS / Linux

#### Temporary (Current Session Only)
```bash
export SUPABASE_URL="https://your-project.supabase.co"
export SUPABASE_KEY="your-anon-key-here"
```

#### Permanent (All Sessions)

Add to your shell configuration file:

**Bash (~/.bashrc or ~/.bash_profile):**
```bash
echo 'export SUPABASE_URL="https://your-project.supabase.co"' >> ~/.bashrc
echo 'export SUPABASE_KEY="your-anon-key-here"' >> ~/.bashrc
source ~/.bashrc
```

**Zsh (~/.zshrc):**
```bash
echo 'export SUPABASE_URL="https://your-project.supabase.co"' >> ~/.zshrc
echo 'export SUPABASE_KEY="your-anon-key-here"' >> ~/.zshrc
source ~/.zshrc
```

---

## Option 2: .env File (Local Development)

Create a `.env` file in the project root:

```bash
# Copy example file
cp .env.example .env
```

Edit `.env`:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key-here
```

⚠️ **Important**: Never commit `.env` to version control (already in `.gitignore`)

---

## Verification

Check if variables are set correctly:

### Windows (PowerShell)
```powershell
echo $env:SUPABASE_URL
echo $env:SUPABASE_KEY
```

### Windows (Command Prompt)
```cmd
echo %SUPABASE_URL%
echo %SUPABASE_KEY%
```

### macOS / Linux
```bash
echo $SUPABASE_URL
echo $SUPABASE_KEY
```

### Python Script
```bash
python -c "from config import SUPABASE_URL, SUPABASE_KEY; print('URL:', SUPABASE_URL); print('Key:', SUPABASE_KEY[:20] + '...')"
```

If configured correctly, you should see your URL and the first 20 characters of your key.

---

## Getting Your Supabase Credentials

1. Go to your Supabase project dashboard
2. Click **Project Settings** (gear icon)
3. Click **API** section
4. Copy:
   - **Project URL** → Use for `SUPABASE_URL`
   - **anon public key** → Use for `SUPABASE_KEY`

---

## Priority Order

The application loads environment variables in this order:

1. **System environment variables** (highest priority)
2. **`.env` file** (fallback)

If a variable is set in both places, the system environment variable takes precedence.

---

## For MCP Client Configuration

If you're using an MCP client (like Claude Desktop), you can pass environment variables directly in the configuration:

### Example: Claude Desktop Config
```json
{
  "mcpServers": {
    "nutrimcp": {
      "command": "python",
      "args": ["C:\\Dev\\Personal\\NutriMCP\\mcp_server.py"],
      "env": {
        "SUPABASE_URL": "https://your-project.supabase.co",
        "SUPABASE_KEY": "your-anon-key-here"
      }
    }
  }
}
```

This overrides both system variables and `.env` file when running through the MCP client.

---

## Security Best Practices

1. **Never commit credentials** to version control
2. **Use system variables for production** - More secure than `.env` files
3. **Use `.env` for local development** - Convenient and gitignored
4. **Rotate keys periodically** - Generate new keys in Supabase dashboard
5. **Use different keys per environment** - Separate keys for dev/staging/prod

---

## Troubleshooting

### "Environment variable is required" error

**Cause**: Neither system variable nor `.env` file has the required value.

**Solutions:**
1. Check system variables are set: `echo $SUPABASE_URL` (or Windows equivalent)
2. Check `.env` file exists and has values
3. Restart terminal after setting system variables
4. If using virtual environment, reactivate it

### Variables not updating

**Windows:**
- Restart terminal after setting system variables
- Check user vs system variables (use user variables)

**macOS/Linux:**
- Run `source ~/.bashrc` (or `~/.zshrc`) after editing
- Restart terminal

### .env file not being read

**Check:**
1. File is named exactly `.env` (not `.env.txt`)
2. File is in project root (same directory as `mcp_server.py`)
3. File has correct syntax (no quotes around values needed)

---

## Quick Test

After setting up, run:

```bash
# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Test configuration
python -c "import config; print('✅ Configuration loaded successfully!')"
```

If you see the success message, your environment is configured correctly!

---

## Current Setup (Your Case)

Since you've set system environment variables:

1. ✅ **No need for .env file** - The app will use your system variables
2. ✅ **System variables take precedence** - Even if .env exists
3. ✅ **Just start the server**: `python mcp_server.py`

Your system environment variables will be used automatically!

