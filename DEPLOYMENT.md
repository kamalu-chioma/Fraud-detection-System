# Deployment Guide

This guide provides detailed instructions for deploying the Fraud Detection System to Vercel.

## Prerequisites

1. **Vercel Account**: Sign up at [vercel.com](https://vercel.com)
2. **Vercel CLI** (optional but recommended):
   ```bash
   npm i -g vercel
   ```
3. **Model Files**: Ensure these files exist in your repository:
   - `data/autoencoder_model.pth`
   - `data/best_threshold.pkl` (or `best_threshold.txt`)

## Quick Deployment

### Method 1: Using Vercel CLI

1. **Login to Vercel:**
   ```bash
   vercel login
   ```

2. **Deploy to preview:**
   ```bash
   vercel
   ```

3. **Deploy to production:**
   ```bash
   vercel --prod
   ```

### Method 2: Using Vercel Dashboard

1. Push your code to GitHub/GitLab/Bitbucket
2. Go to [vercel.com/new](https://vercel.com/new)
3. Import your repository
4. Vercel will auto-detect Python and use the `vercel.json` configuration
5. Click "Deploy"

## Important Configuration

### Model Files

The deployment requires the model files to be committed to your repository. Make sure:

1. **Check .gitignore**: Ensure model files aren't ignored:
   ```bash
   git check-ignore data/autoencoder_model.pth
   git check-ignore data/best_threshold.pkl
   ```
   If they're ignored, update `.gitignore` accordingly.

2. **Commit model files:**
   ```bash
   git add data/autoencoder_model.pth data/best_threshold.pkl
   git commit -m "Add model files for deployment"
   git push
   ```

### File Size Considerations

- **PyTorch**: The default PyTorch package is large (~150MB)
- **Vercel Limit**: Serverless functions have a 50MB limit

**Solutions:**

1. **Use CPU-only PyTorch** (recommended):
   
   Update `requirements.txt`:
   ```txt
   --extra-index-url https://download.pytorch.org/whl/cpu
   torch==2.1.0+cpu
   ```

2. **Or use environment variables** to load models from external storage:
   - AWS S3
   - Google Cloud Storage
   - Or any object storage service

### Environment Variables

If needed, you can set environment variables in Vercel:

1. Go to your project settings
2. Navigate to "Environment Variables"
3. Add any required variables

Currently, no environment variables are required for basic deployment.

## Testing the Deployment

After deployment, test the endpoints:

1. **Health Check:**
   ```bash
   curl https://your-app.vercel.app/health
   ```

2. **Web Interface:**
   Navigate to `https://your-app.vercel.app/` in your browser

3. **API Test:**
   ```bash
   curl -X POST https://your-app.vercel.app/predict \
     -H "Content-Type: application/json" \
     -d '{"features": [0.496, -0.138, 0.647, ...]}'
   ```

## Troubleshooting

### Build Fails

**Issue**: Build fails during dependency installation
- **Solution**: Check build logs, ensure all dependencies in `requirements.txt` are valid
- **PyTorch**: Try using CPU-only version if size is an issue

### Model Not Found

**Issue**: "Model not found" error after deployment
- **Solution**: 
  - Verify model files are committed to git
  - Check file paths in `app.py` are correct
  - Ensure files are in the `data/` directory

### Function Timeout

**Issue**: Requests timeout
- **Solution**: 
  - Vercel has a 10-second timeout on Hobby plan
  - Consider optimizing model loading (cache model in global scope)
  - Upgrade plan for longer timeouts

### Large Deployment Size

**Issue**: Deployment exceeds size limits
- **Solution**:
  1. Use PyTorch CPU-only version
  2. Optimize model size (quantization, pruning)
  3. Use external model storage

## Monitoring

- Check deployment logs in Vercel dashboard
- Monitor function invocations and errors
- Set up alerts for failures

## Updating the Model

To update the deployed model:

1. Train new model locally
2. Save to `data/autoencoder_model.pth`
3. Update threshold to `data/best_threshold.pkl`
4. Commit and push changes
5. Redeploy:
   ```bash
   vercel --prod
   ```

## Alternative Deployment Options

If Vercel doesn't meet your needs, consider:

- **Heroku**: Traditional platform, good for Flask apps
- **AWS Lambda**: Serverless with larger size limits
- **Google Cloud Run**: Containerized deployment
- **Railway**: Simple deployment platform
- **Render**: Alternative to Heroku

For these platforms, you may need to adjust the configuration files accordingly.

