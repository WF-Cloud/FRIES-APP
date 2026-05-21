package com.example.fries

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.example.fries.ui.theme.BLACK
import com.example.fries.ui.theme.FRIESTheme
import com.example.fries.ui.theme.FriesYellow
import androidx.compose.runtime.*
import androidx.compose.ui.res.painterResource
import androidx.navigation.NavController
import kotlinx.coroutines.delay
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import androidx.core.content.FileProvider
import coil.compose.AsyncImage
import java.io.File
import android.Manifest

class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        enableEdgeToEdge()

        setContent {
            FRIESTheme {
                AppNavigation()
            }
        }
    }
}

@Composable
fun AppNavigation() {

    val navController = rememberNavController()

    NavHost(
        navController = navController,
        startDestination = "loading"
    ) {

        composable("loading"){
            LoadingScreen(navController)
        }

        composable("home") {
            HomeScreen(navController)
        }

        composable("camera") {
            CameraScreen(navController)
        }
    }
}


@Composable
fun LoadingScreen(navController: NavController) {
    LaunchedEffect(Unit) {
        delay(1500)

        navController.navigate("home") {
            popUpTo("loading") {inclusive = true}
        }

    }

    Box(
        modifier = Modifier.fillMaxSize(),
        contentAlignment = Alignment.Center
        )
    {
        Column(

        ) {

            Text (
                text = "Welcome to Fries!",
                fontSize = 35.sp,
                fontWeight = FontWeight.Bold
            )

            Text (
                text = "Starting App...",
                fontSize = 22.sp,
                fontWeight = FontWeight.Bold
            )

        }

    }
}

@Composable
fun HomeScreen(navController: NavController) {

    Box(
        modifier = Modifier.fillMaxSize()
    ) {

        Text(
            text = "Main Page",
            style = MaterialTheme.typography.headlineMedium,
            modifier = Modifier.align(Alignment.Center)
        )

        Row(
            modifier = Modifier
                .align(Alignment.BottomCenter)
                .padding(bottom = 44.dp)
                .fillMaxWidth(0.75f)
                .background(
                    color = FriesYellow,
                    shape = RoundedCornerShape(30.dp)
                )
                .padding(horizontal = 2.dp, vertical = 14.dp),

            horizontalArrangement = Arrangement.SpaceEvenly,
            verticalAlignment = Alignment.CenterVertically
        ) {

            IconButton(onClick = { }) {

                Icon(
                    painter = painterResource(id = R.drawable.bookmark),
                    contentDescription = "Bookmarks",
                    modifier = Modifier.size(35.dp)

                )
            }

            IconButton(onClick = { navController.navigate("camera")}) {

                Icon(
                    painter = painterResource(id = R.drawable.scan),
                    contentDescription = "Scan",
                    modifier = Modifier.size(40.dp)
                )
            }

            IconButton(onClick = { }) {

                Icon(
                    imageVector = Icons.Default.Person,
                    contentDescription = "Profile",
                    modifier = Modifier.size(40.dp)
                )
            }
        }
    }
}

@Composable
fun CameraScreen(navController: NavController) {

    val context = LocalContext.current

    var imageUri by remember {
        mutableStateOf<Uri?>(null)
    }

    val photoFile = remember {
        File.createTempFile(
            "captured_",
            ".jpg",
            File(context.cacheDir, "images").apply {
                mkdirs()
            }
        )
    }

    val photoUri = FileProvider.getUriForFile(
        context,
        "${context.packageName}.fileprovider",
        photoFile
    )

    val cameraLauncher =
        rememberLauncherForActivityResult(
            contract = ActivityResultContracts.TakePicture()
        ) { success ->

            if (success) {
                imageUri = photoUri
            }
        }

    val permissionLauncher =
        rememberLauncherForActivityResult(
            ActivityResultContracts.RequestPermission()
        ) { granted ->
            if (granted) {
                cameraLauncher.launch(photoUri)
            }
        }

    LaunchedEffect(Unit) {
        permissionLauncher.launch(Manifest.permission.CAMERA)
    }

    Box(
        modifier = Modifier.fillMaxSize(),
        contentAlignment = Alignment.Center
    ) {

        if (imageUri != null) {

            AsyncImage(
                model = imageUri,
                contentDescription = "Captured Image",
                modifier = Modifier.fillMaxSize()
            )
        }

        Button(
            onClick = {
                navController.popBackStack()
            },

            modifier = Modifier
                .align(Alignment.TopStart)
                .padding(16.dp)
        ) {

            Text("Back")
        }
    }
}